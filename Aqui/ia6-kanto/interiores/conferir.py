"""Confere o índice, as baterias e os controles gravados sem iniciar um emulador."""
import csv
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODS = ROOT / 'mods/hoenn'
sys.path.insert(0, str(HERE.parent / 'progressao-17-22'))
from verificar import check_state, controls, digest, sections

PATCH = MODS / 'gen1-4-lavender-workshop'
TOWER = 'PokemonTower_1F_Frlg'
CITY = 'LavenderTown_Frlg'
SHOP = 'JourneyLavenderWorkshop'
STEPS = [TOWER, 21, 9]
PUBLIC = {188: 'v11', 189: 'eon', 190: 'birth', 192: 'recovery'}
SEED = (HERE.parent / 'saves/normal-campeao-kanto-e-hoenn.sav').read_bytes()
_, SLOT, _ = sections(SEED)


def table(path):
    with path.open(encoding='utf-8') as fp:
        return list(csv.DictReader(fp, delimiter='\t'))


rows = table(HERE / 'matriz.tsv')
ids = {r['mapa']: (int(r['grupo']), int(r['numero'])) for r in rows}
ids.update({CITY: (37, 4), 'VerdanturfTown': (0, 14), 'JourneyMossdeepSailorsLodge': (76, 30)})


def fixture(values):
    """Aplica somente as variáveis de cenário do ensaio a uma cópia do save."""
    data = bytearray(SEED)
    for slot, value in values.items():
        pos = 8600 + 2 * (int(slot, 16) - 0x4000)
        index = 1 + pos // 3968
        offset = SEED.index(SLOT[index])
        struct.pack_into('<H', data, offset + pos % 3968, value)
        total = sum(struct.unpack_from('<992I', data, offset)) & 0xffffffff
        struct.pack_into('<H', data, offset+4086, (total + (total >> 16)) & 65535)
    return bytes(data)


def load(z, folder, rom, parent=SEED, save=True, league=False):
    row = json.loads(z.read(folder + '/resultado.json'))
    assert row['rom'] == rom and row['input'] == digest(parent), folder
    controls(row, 0 if folder.endswith('/antigo') else 1900)
    if not save:
        return row
    raw = z.read(folder + '/jogo.sav')
    assert row['output'] == digest(raw)
    gen, current, previous = sections(raw)
    last, source, _ = sections(parent)
    if folder == 'tenda':
        # A atendente grava automaticamente antes do desafio.
        assert gen == last+2 and len(previous) == 14
        assert struct.unpack_from('<HHBB', previous[1]) == (6, 6, 6, 0)
    else:
        assert gen == last+1 and previous == source, folder
    controls({'controls': row['cold']}, 0)
    state = row.get('before', row.get('state'))
    check_state(raw, row['after'] if league else state)
    name, x, y = state['map']
    assert struct.unpack_from('<HHBB', current[1]) == (x, y, *ids[name]), folder
    if 'before' in row:
        assert row['after'] == state, folder
    return row


def tower(z, edition, old):
    repairs = json.loads((PATCH/'validation.json').read_text())[edition]
    old_save = z.read('torre/base/antes/jogo.sav')
    for stage, label in [(187, 'base'), *PUBLIC.items()]:
        base = 'torre/' + label
        parent = old if stage == 187 else repairs[label]['parent']
        broken = load(z, base+'/antes', parent)
        assert broken['state']['map'] == STEPS
        assert broken['attempts'] == [STEPS]*3 + [[SHOP, 8, 10]]
        if stage == 187:
            continue
        meta = repairs[label]
        assert digest((PATCH / meta['patch']).read_bytes()) == meta['bps']
        new = load(z, base+'/novo', meta['target'])
        repair = load(z, base+'/antigo', meta['target'], old_save)
        for case in new, repair:
            assert case['edition'] == edition and case['stage'] == stage
            assert case['path']['cidade'] == [CITY, 18, 7]
        assert new['path'] == {
            'inicio': [CITY, 18, 7], 'entrada': [TOWER, 11, 18],
            'escadas': [TOWER, 21, 10], 'patamar': STEPS, 'oficina': [SHOP, 8, 10],
            'dentro': [SHOP, 8, 9], 'continue': [SHOP, 8, 9], 'volta': STEPS,
            'andar2': ['PokemonTower_2F_Frlg', 18, 10], 'andar1': [TOWER, 18, 9],
            'cidade': [CITY, 18, 7]}
        assert new['after']['map'] == new['path']['continue']
        assert repair['path'] == {'patamar': STEPS, 'passo': [TOWER, 21, 10],
                                  'cidade': [CITY, 18, 7], 'continue': [CITY, 18, 7]}
        assert repair['after']['map'] == repair['path']['continue']
    for n in (488, 491, 492):
        row = json.loads(z.read(f'legado/{n}/resultado.json'))
        assert row['rom'] == repairs['birth']['target']
        assert row['after']['map'][0] == f'JourneyLegendRoom{n:04}'
        controls({'controls': row['cold']}, 0)
        with ZipFile(ROOT / 'Aqui/provas-gen1-4/ia4/camaras/antes-de-lavender' / (edition+'.zip')) as original:
            assert row['input'] == digest(original.read(f'{edition}-{n}.sav'))


def check(z, edition):
    source = MODS / 'gen1-4-wishstar-clue/interiores-area/validation.json'
    rom = json.loads(source.read_text())[edition]['output_sha256']
    assert len(z.namelist()) == len(set(z.namelist()))
    assert z.testzip() is None
    assert sum(n.endswith('/jogo.sav') for n in z.namelist()) == 147
    for filename in z.namelist():
        assert filename.endswith(('.sav', '.png', '.json'))
        if filename.endswith('.png'):
            assert struct.unpack_from('>II', z.read(filename), 16) == (240, 160)
    homes = set()
    for i, item in enumerate(rows):
        p, name, kind = item['pasta'], item['mapa'], item['caso']
        if i in (6, 7, 96, 107, 164):
            continue
        if kind == 'SAVE':
            assert p == f'salas/{i:03}'
            values = json.loads(z.read(p+'/resultado.json')).get('values', {})
            r = load(z, p, rom, fixture(values))
            assert r['after']['map'][0] == name != item['entrada']
            assert r['start'][0] == r['last'][0] == item['entrada'] == item['retorno']
            if i in (140, 154):
                assert r['battle']['trainer'] == {140: 1176, 154: 903}[i]
                assert r['battle']['outcome'] == 1
        else:
            assert kind in ('sala', 'quarto')
            home = int(p.split('/')[1])
            r = load(z, p, rom, fixture({'40f7': home, '40fd': int(home <= 16)}))
            assert r['home'] == home
            assert r['bedroom'] == r['after']['map'][0] == r['second'][0]
            assert r['start'][0] == r['last'][0] == r['city']
            assert r['first'][0] == r['third'][0] == r['original']
            assert name == r['living' if kind == 'sala' else 'bedroom']
            homes.add((kind, home))
    assert len(homes) == 58
    r = load(z, 'liga', rom, league=True)
    assert r['battle']['trainer'] == 1475 and r['battle']['outcome'] == 1
    assert r['state']['map'][0] == rows[96]['mapa']
    assert r['after']['map'] == ['PalletTown_PlayersHouse_2F_Frlg', 6, 6]
    assert r['after']['badges'] == r['state']['badges']
    r = load(z, 'tenda', rom)
    assert r['first'][0] == rows[164]['mapa']
    assert r['start'] == r['after']['map'] == ['VerdanturfTown', 3, 8]
    r = load(z, 'porto', rom, save=False)
    assert r['first'][0] == 'JourneyPetalburgHarbor' and r['last'][0] == 'Route104'
    assert rows[107]['caso'] == 'substituído' and rows[6]['caso'] == 'abertura'
    assert rows[7]['mapa'] == SHOP and rows[7]['caso'] == 'reparo'
    tower(z, edition, rom)


def check_opening(z, edition):
    repair = json.loads((PATCH/'validation.json').read_text())[edition]['recovery']
    rom = repair['target']
    assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
    for region, origin, city, room in (
            ('Hoenn', 0, ['LittlerootTown', 4, 10], ['LittlerootTown_BrendansHouse_1F', 8, 7]),
            ('Kanto', 1, ['PalletTown_Frlg', 8, 10], ['PalletTown_PlayersHouse_2F_Frlg', 6, 6])):
        folder = edition+'/'+region
        row = json.loads(z.read(folder+'/resultado.json'))
        assert row['rom'] == rom and row['input'] == digest(b'\xff'*131072)
        controls(row, 0)
        assert row['truck']['map'] == [rows[6]['mapa'], 2, 2]
        assert row['city'] == city and row['arrival']['map'] == room
        for state in (row['truck'], row['arrival']):
            assert state['fast'] == 2 and state['ff']
            assert state['origin'] == origin and not state['badges'] and not state['party']
        for key in ('fast', 'escolha', 'confirma', 'caminhao', 'cidade', 'casa'):
            assert struct.unpack_from('>II', z.read(folder+'/'+key+'.png'), 16) == (240, 160)
    layouts = set()
    for tag, name, city, port in (
            ('rota', rows[107]['mapa'], ['Route104', 16, 51], 'JourneyPetalburgHarbor'),
            ('ilha', 'JourneyMossdeepSailorsLodge', ['MossdeepCity', 5, 31], 'JourneyMossdeepHarbor')):
        row = load(z, edition+'/'+tag, rom)
        assert row['after']['map'] == [name, 5, 7] and tuple(row['id']) == ids[name]
        assert row['outside'] == row['last'] == city
        assert row['first'] == [port, 11, 14]
        layouts.add(row['layout'])
    assert len(layouts) == 1 and ids[rows[107]['mapa']] != ids['JourneyMossdeepSailorsLodge']


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use python3 sem -O para executar as verificações.')
    original = table(HERE.parent / 'primeira-rodada/interiores.tsv')
    assert len(original) == len(rows) == len({ids[r['mapa']] for r in rows}) == 166
    for i, (ref, item) in enumerate(zip(original, rows)):
        assert int(item['id']) == i
        assert ids[item['mapa']] == (int(ref['grupo']), int(ref['numero']))
    for edition in ('Normal', 'Hard'):
        with ZipFile(HERE / (edition+'.zip')) as archive:
            check(archive, edition)
        with ZipFile(HERE / 'abertura-e-portos.zip') as archive:
            check_opening(archive, edition)
        print(edition, '· 166 IDs, 149 baterias, duas aberturas e quatro variantes do reparo conferidas')
