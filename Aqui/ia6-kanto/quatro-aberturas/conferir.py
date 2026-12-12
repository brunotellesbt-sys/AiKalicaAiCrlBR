"""Confere os saves, o percurso e as provas da entrada das casas sem executar mGBA."""
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[2] / 'mods/hoenn'
PATCH = MODS / 'gen1-4-sevii-homes'
sys.path.insert(0, str(HERE.parent / 'progressao-17-22'))
from verificar import check_state, controls, digest, sections, u16

BLANK = b'\xff' * 131072
# Origem, chegada antes da mudança, quarto, casa, ID, posição do jogador, rua.
HOMES = {
    2: (1, ['ViridianCity_Frlg', 27, 8], 'JourneyFamilyBedroom01', 'ViridianCity_House_Frlg',
        (39, 0), (9, 6), ['ViridianCity_Frlg', 25, 12]),
    10: (2, ['OneIsland_TreasureBeach_Frlg', 20, 4], 'JourneyFamilyBedroom09', 'OneIsland_House1_Frlg',
         (64, 2), (9, 6), ['OneIsland_Frlg', 19, 10]),
    18: (0, ['OldaleTown', 7, 4], 'JourneyHoennBedroom01', 'OldaleTown_House1',
         (2, 0), (8, 4), ['OldaleTown', 5, 8]),
}


def load(z, folder, rom, source, images):
    row = json.loads(z.read(folder + '/resultado.json'))
    assert row['input'] == digest(source) and row['rom'] == rom, folder
    controls(row, 0)
    if 'cold' in row:
        controls({'controls': row['cold']}, 0)
    for tag in images.split():
        assert z.read(f'{folder}/{tag}.png').startswith(b'\x89PNG\r\n\x1a\n')
    return row


def battery(data, row, version):
    before = row['before']
    assert before == row['after'] and row['output'] == digest(data)
    check_state(data, before)
    counter, current, previous = sections(data)
    assert counter == version
    if version == 1:
        assert previous is None
    save = b''.join(current[i][:3968] for i in (1, 2, 3))
    home = before['home']
    assert u16(save, 8600 + 2*0xf7) == home
    assert struct.unpack_from('<hhBB', save) == (*before['map'][1:], *HOMES[home][4])
    assert current[0][16] == before['gender'] == (before['hero'] - 1) % 2
    assert all(save[7728 + f//8] & (1 << (f % 8)) for f in (0xe3, 0x1173))
    key = u16(current[0], 0xb4)
    counts = [u16(save, i+2) ^ key for i in range(3856, 4240, 4) if u16(save, i) == 0x2c6]
    assert counts == before['rods'] == [1] and before['flags'] == [True, True]
    return current, previous


def opening(z, edition, manifest, n, hero):
    folder = f'casas/{n:02}/{hero}'
    row = load(z, folder, manifest['parent'], BLANK,
               'fast pick1 gender pick2 choice city home first-0 prof-0 father-1 save2 continue again-0 reenter return')
    assert (row['edition'], row['home'], row['hero']) == (edition, n, hero)
    origin, arrival, room, house, _, pos, street = HOMES[n]
    assert row['truck']['map'] == ['InsideOfTruck', 2, 2]
    assert row['city'] == arrival and row['arrival']['map'] == [room, 6, 6]
    for stage in ('truck', 'arrival', 'down', 'first', 'starter', 'before'):
        state = row[stage]
        assert state['hero'] == hero and state['origin'] == origin and state['badges'] == []
        assert state['fast'] == 2 and state['ff']
        if stage not in ('starter', 'before'):
            assert not state['party']
    for stage in ('down', 'first', 'starter'):
        state = row[stage]
        assert state['home'] == n and state['map'][0] == house
        assert state['flags'] == [False, False] and state['rods'] == []
    assert row['first']['map'] == row['before']['map'] == [house, *pos]
    mon, = row['starter']['party']
    assert mon['species'] == (252 if n == 18 else 1) and mon['level'] == 5
    assert row['starter']['party'] == row['before']['party']
    data = z.read(folder + '/jogo.sav')
    current, _ = battery(data, row, 1)
    assert row['after'] == row['again']
    assert row['outside'] == row['returned'] == dict(row['before'], map=street)
    assert row['inside'] == dict(row['before'], map=[house, {2: 4, 10: 5, 18: 9}[n], 8])
    if n == 10:
        new = load(z, f'retomada/{hero}', manifest['target'], data, 'continue again-0 entered down')
        assert new['again'] == new['before'] == row['before']
        assert new['outside'] == new['returned'] == row['outside']
        assert new['inside'] == dict(row['before'], map=[house, 4, 8])
        combined = load(z, f'conjunta/retomada/{hero}', manifest['both'], data, 'continue again-0 entered down')
        assert dict(combined, rom=new['rom']) == new
        if hero == 1:
            old = load(z, 'lateral', manifest['parent'], data, 'continue outside entered')
            assert old['target'] == manifest['target'] and old['before'] == row['inside']
            _, previous = battery(z.read('lateral/jogo.sav'), old, 2)
            assert current == previous
            assert old['street'] == old['last'] == new['outside'] and old['entered'] == new['inside']


def doors(z, old, manifest, home):
    folder = f'casas/{home:02}'
    src = old.read(folder + '/jogo.sav')
    ref = json.loads(old.read(folder + '/resultado.json'))
    matched = []
    versions = [('base', 'parent'), ('patch', 'target'), ('area', 'with_area'), ('both', 'both')]
    for version, key in versions:
        row = load(z, f'portas/{home:02}/{version}', manifest[key], src, 'continue entered down60 last')
        check_state(src, row['before'])
        assert row['before']['map'] == ref['after']['map'] and row['before']['home'] == home
        assert row['street'] == ref['last']
        x = 5 if home != 2 and version == 'base' else 4
        assert row['entered'] == dict(row['before'], map=[ref['original'], x, 8])
        assert row['last'] == dict(row['before'], map=ref['last'])
        assert row['down'] == (row['entered'] if x == 5 else row['last'])
        seq = row['controls']
        stop, = [i for i, (_, frames, key) in enumerate(seq) if (frames, key) == (60, 32)]
        assert seq[stop+1][1:] == [175, 0]
        assert len(seq) == stop + (6 if x == 5 else 2)
        matched.append(seq[:stop+2])
    assert matched[0] == matched[1] == matched[2] == matched[3]


def main():
    records = json.loads((PATCH / 'validation.json').read_text())
    public = json.loads((MODS / 'gen1-4-norman/completa/lavaridge.json').read_text())
    for ed in ('Normal', 'Hard'):
        m = records[ed]
        extra = json.loads((PATCH / 'surf.json').read_text())[ed]
        for tag in ('surf', 'both'):
            assert digest((PATCH / f'{ed}-{tag}.bps').read_bytes()) == extra[tag]['bps']
        m['both'] = extra['both']['target']
        assert public[ed] == m['parent'] and digest((PATCH / (ed + '.bps')).read_bytes()) == m['bps']
        with ZipFile(HERE / (ed + '.zip')) as z, ZipFile(HERE.parent / 'interiores' / (ed + '.zip')) as old:
            assert z.testzip() is None
            for home in HOMES:
                for hero in range(1, 5):
                    opening(z, ed, m, home, hero)
            if ed == 'Normal':
                for home in range(10, 17):
                    data = old.read(f'casas/{home}/jogo.sav')
                    top = load(z, f'salas/{home}', m['target'], data, 'top')['top']
                    assert top['home'] == home and top['map'][1:] == [6, 3]
            for home in (2, *range(10, 17)):
                doors(z, old, m, home)
            lock = load(z, 'inicial', m['target'], BLANK, 'before gate backroom')
            other = load(z, 'conjunta/inicial', m['both'], BLANK, 'before gate backroom')
            assert dict(other, rom=m['target']) == lock
            assert lock['before'] == lock['back'] and not lock['before']['party']
            assert lock['before']['map'] == ['OneIsland_House1_Frlg', 4, 7]
        print(ed, 'OK — 12 aberturas, 4 retomadas em 2 versões, save lateral, bloqueio e 8 portas em 4 versões')


if __name__ == '__main__':
    main()
