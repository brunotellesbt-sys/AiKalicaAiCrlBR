"""Confere as evidências e as baterias Gen 1–4 sem abrir o emulador."""
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[2] / 'mods/hoenn'
sys.path.insert(0, str(HERE.parent / 'progressao-17-22'))
from verificar import check_state, controls, digest, sections, u16

HEROES = ('Red', 'Leaf', 'Brendan', 'May')
# Em ordem de protagonista, conforme docs/badge-story.md.
LOCAL = {2: ('Leaf', 'Red', 'Leaf', 'Red'), 18: ('May', 'Brendan', 'May', 'Brendan')}
OTHER = ('Brendan', 'May', 'Red', 'Leaf')
ORIGIN = {2: 1, 10: 2, 18: 0}
CITY = {2: 'Viridian', 10: 'One Island', 18: 'Oldale'}
VIRIDIAN = 'ViridianCity_PokemonCenter_1F_Frlg'
OLDALE = 'OldaleTown_PokemonCenter_1F'
ISLAND = 'OneIsland_PokemonCenter_1F_Frlg'
ROUTES = {22: ['Route22_Frlg', 33, 6], 103: ['Route103', 9, 3]}
CENTERS = {2: [VIRIDIAN, 7, 4], 10: [ISLAND, 12, 2], 18: [OLDALE, 7, 4]}
BOAT = ['OneIsland_TreasureBeach_Frlg'] * 2 + ['JourneySeviiOneHarbor'] * 2 + [
    'JourneyPalletHarbor', 'PalletTown_Frlg', 'Route1_Frlg', 'ViridianCity_Frlg']
TEAMS = {22: [16, 4], 103: [255]}
MOVES = {16: [143, 38, 413, 355], 4: [311, 126, 315, 214], 255: [315, 387, 257, 126]}
SPECIES = {16: 'Pidgey', 4: 'Charmander', 255: 'Torchic'}


def read(z, folder, source, rom, images):
    row = json.loads(z.read(folder + '/resultado.json'))
    assert row['input'] == digest(source) and row['rom'] == rom, folder
    controls(row, 0)
    if 'cold' in row:
        controls({'controls': row['cold']}, 0)
    for tag in images.split():
        png = z.read(f'{folder}/{tag}.png')
        assert png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II', png, 16) == (240, 160)
    return row


def check_profile(raw, state, home, hero):
    check_state(raw, state)
    gen, slot, prev = sections(raw)
    save = b''.join(slot[i][:3968] for i in (1, 2, 3))
    assert state['hero'] == hero and state['origin'] == ORIGIN[home]
    assert state['home'] == home == u16(save, 8600 + 2*0xf7)
    assert state['gender'] == slot[0][16] == (hero-1) % 2
    assert slot[0][0x98:0x9a] == bytes([hero, 0xa5 ^ hero])
    assert state['badges'] == [] and state['meet'] == state['ports'] == 0
    assert state['route22'] == u16(save, 8600 + 2*0x154)
    assert state['route103'] == bool(save[7728 + 0x82//8] & (1 << (0x82 % 8)))
    assert state['flags'] == [True, True]
    assert all(save[7728 + f//8] & (1 << (f % 8)) for f in (0xe3, 0x1173))
    key = u16(slot[0], 0xb4)
    rods = [u16(save, i+2) ^ key for i in range(3856, 4240, 4) if u16(save, i) == 0x2c6]
    assert state['rods'] == rods == [1]
    assert struct.unpack_from('<hhBB', save) == (*state['map'][1:], *MAP_IDS[state['map'][0]])
    return gen, slot, prev


def saved(z, folder, row, src, state):
    raw = z.read(folder + '/jogo.sav')
    assert digest(raw) == row['output'] and state == row['after']
    gen, _, prev = check_profile(raw, state, row['home'], row['hero'])
    old, slot, _ = sections(src)
    assert gen == old + 1 and prev == slot
    return raw


def team(members, route):
    assert [m['species'] for m in members] == TEAMS[route]
    for m in members:
        assert m['moves'] == MOVES[m['species']] and m['hp'] == m['max_hp'] > 0
        assert 1 <= m['level'] <= 100
    return ', '.join(f"{SPECIES[m['species']]} {m['level']}" for m in members)


def identity(row, route, rival, hero):
    name = bytes(187 + ord(c) - ord('A') for c in rival.upper())
    assert bytes.fromhex(row['line']).startswith(name + b'\xf0')
    assert bytes.fromhex(row['message']).endswith(name + b'\xab\xfb')
    assert row['challenge'].endswith('?' + rival.upper() + '?')
    assert '?' + rival.upper() + ' sent out ' in row['sent']
    assert row['trainer'] == (1085 if route == 22 else (532 if hero % 2 else 523))
    assert row['trigger'] == ROUTES[route]
    team(row['opponent'], route)


MAP_IDS = {
    'ViridianCity_House_Frlg': (39, 0), 'OneIsland_House1_Frlg': (64, 2),
    'OldaleTown_House1': (2, 0), 'Route22_Frlg': (37, 41), 'Route103': (0, 18),
    VIRIDIAN: (39, 4), ISLAND: (64, 0), OLDALE: (2, 2),
}
PATCH = MODS / 'gen1-4-pallet-welcome'
sys.path.insert(0, str(PATCH))
from build import LINES, encode


def visit(row, home, route, local, edited, source, rival):
    steps = row['crossings']
    maps = [p[0] for p in steps]
    if local:
        assert maps == (BOAT if home == 10 else [])
        assert row['street'][0] == {2: 'ViridianCity_Frlg', 10: 'OneIsland_Frlg', 18: 'OldaleTown'}[home]
        return
    if route == 103:
        assert maps == ['ViridianCity_Frlg'] * 2 + [VIRIDIAN] * 2 + [OLDALE] * 2 + ['OldaleTown']
        assert len(row['before']['party']) == 1
        return
    assert maps == ['OldaleTown'] * 2 + [OLDALE] * 2 + [VIRIDIAN] * 2 + [
        'ViridianCity_Frlg', 'Route1_Frlg', 'PalletTown_Frlg', 'PalletTown_Frlg',
        'PalletTown_ProfessorOaksLab_Frlg']
    assert steps[-2][1:] == [12, 1] and row['one'][0] == 'Route1_Frlg'
    assert row['city'][0] == 'ViridianCity_Frlg'
    gift = row['gift']
    lead, extra = gift['party']
    assert gift == dict(row['start'], map=steps[-1], party=[lead, extra], route22=1)
    assert [lead] == row['start']['party'] and extra['species'] == 1 and extra['level'] == 5
    assert row['before']['party'][1:] == [extra]
    name = encode(rival.upper())[:-1]
    if edited:
        player = sections(source)[1][0][:7].split(b'\xff')[0]
        expected = [encode(t)[:-1].replace(b'\xfd\x06', name).replace(b'\xfd\x01', player)
                    for _, _, _, t in LINES]
        scene = [bytes.fromhex(line) for _, line in row['scene']]
        assert scene[:-1] == expected and name in scene[-1]
    else:
        assert digest(bytes.fromhex(row['warning']) + b'\xff') == LINES[1][2]
        greeting = bytes.fromhex(row['greeting'])
        assert greeting.startswith(name) and digest(b'\xfd\x06' + greeting[len(name):] + b'\xff') == LINES[2][2]


def win(z, folder, ed, home, hero, source, rom, route, rival, previous=None, edited=False):
    local = previous is None
    photos = 'inicio fala desafio envio vitoria save-real continue sem-repetir'
    if local:
        photos += ' rua' + (' barco-menu1 barco-chegada way-8' if home == 10 else '')
    else:
        photos += ' rota-4 rota-5'
        if home == 18:
            photos += ' rota-10 rota-11 oak gift1 gift3 recebido rota1'
            photos += ' cena0 cena4 cena12 cena16 cena17' if edited else ' greeting warning6'
    row = read(z, folder, source, rom, photos)
    assert (row['edition'], row['home'], row['hero']) == (ed, home, hero)
    start, end = row['start'], row['before']
    gen, _, _ = check_profile(source, start, home, hero)
    assert gen == (1 if local else 2)
    if local:
        starter, = start['party']
        assert starter['species'] == (252 if home == 18 else 1) and starter['level'] == 5
        assert start['route22'] == int(home != 18) and not start['route103']
    else:
        assert previous['after'] == start
    visit(row, home, route, local, edited, source, rival)
    identity(row, route, rival, hero)
    assert row['outcome'] == 1 and row['boosts']
    assert end['map'] == ROUTES[route] and end == row['repeat']
    assert end['route22'] == (0 if local and route == 103 else 2)
    assert end['route103'] == (not local or route == 103)
    assert end['party'][0]['species'] == start['party'][0]['species']
    assert row['cold'][-1][1:] == [240, 0]
    keys = {k for t, _, k in row['cold'] if t >= 2450}
    assert {64, 128}.issubset(keys) and (route == 22 or 256 in keys)
    return row, saved(z, folder, row, source, end)


def loss(z, folder, source, local, route, retry=False):
    home = local['home']
    photos = 'desafio fim depois'
    if retry:
        photos += ' save-real continue fala revanche' + (' barco-menu1' if home == 10 else '')
    row = read(z, folder, source, local['rom'], photos)
    assert row['outcome'] == 2 and 'boosts' not in row
    assert row['party'] == local['start']['party']
    assert row['ret'] == dict(local['start'], map=CENTERS[home])
    assert (row['trainer'], row['message']) == (local['trainer'], local['message'])
    team(row['opponent'], route)
    stop = local['boosts'][0]
    assert [x for x in row['controls'] if x[0] < stop] == [x for x in local['controls'] if x[0] < stop]
    assert {k for t, _, k in row['controls'] if stop <= t < row.get('loss_end', 10**6)} == {0, 256}
    if retry:
        assert (row['edition'], row['hero'], row['home']) == (local['edition'], 1, home)
        saved(z, folder, row, source, row['ret'])
        assert row['second'] == row['message'] and row['trainer2'] == row['trainer']
        assert row['line'] == local['line'] and row['trigger'] == local['trigger']
        assert [p[0] for p in row['crossings']] == (BOAT if home == 10 else [])
        team(row['rival2'], route)
    return row


def verify():
    metadata = json.loads((PATCH / 'validation.json').read_text())
    joint = json.loads((PATCH / 'joint.json').read_text())
    parents = json.loads((MODS / 'gen1-4-varas-sevii/manifest.json').read_text())
    table = [['edição', 'cidade', 'jogador', 'rota_local', 'rival_local', 'equipe_local_com_reforço',
              'rota_seguinte', 'rival_seguinte', 'equipe_seguinte_com_reforço', 'vitórias_com_continue',
              'equipe_local_sem_reforço', 'ataques_adversários_observados', 'resultado_sem_reforço',
              'novo_desafio_após_continue', 'fala_de_pallet_na_candidata']]
    for ed in ('Normal', 'Hard'):
        meta = metadata[ed]
        assert digest((PATCH / (ed + '.bps')).read_bytes()) == meta['bps']
        rom = meta['parent']
        assert rom == parents[ed]['rom_sha256']
        with ZipFile(HERE / (ed + '.zip')) as z, ZipFile(HERE.parent / 'quatro-aberturas' / (ed + '.zip')) as old:
            assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist()))
            assert sum(f.endswith('.sav') for f in z.namelist()) == 32
            for home in CITY:
                first, second = (103, 22) if home == 18 else (22, 103)
                for hero, player in enumerate(HEROES, 1):
                    prefix = f'{home:02}/{hero}/'
                    rival = LOCAL[18 if home == 18 else 2][hero-1]
                    other = OTHER[hero-1]
                    source = old.read('casas/' + prefix + 'jogo.sav')
                    local, won = win(z, prefix + 'local', ed, home, hero, source, rom, first, rival)
                    away, _ = win(z, prefix + 'outra', ed, home, hero, won, rom, second, other, local)
                    natural = loss(z, prefix + 'sem-reforco', source, local, first)
                    if hero == 1:
                        loss(z, prefix + 'retorno', source, local, first, retry=True)
                    if home == 18:
                        edited, _ = win(z, prefix + 'ajuste', ed, home, hero, won, meta['target'],
                                        second, other, local, edited=True)
                        for key in ('line', 'message', 'trigger', 'trainer', 'crossings'):
                            assert edited[key] == away[key]
                        if hero == 1:
                            merged, _ = win(z, prefix + 'conjunta', ed, home, hero, won, joint[ed]['target'],
                                            second, other, local, edited=True)
                            assert merged['scene'] == edited['scene'] and merged['gift'] == edited['gift']
                    moves = [t.split(' used ')[1].rstrip('?').replace('?', ' ')
                             for _, t in natural['texts'] if t.startswith('The opposing ')]
                    assert moves
                    table.append([ed, CITY[home], player, str(first), rival, team(local['opponent'], first),
                                  str(second), other, team(away['opponent'], second), '2',
                                  team(natural['opponent'], first), ', '.join(moves), 'derrota',
                                  'sim' if hero == 1 else 'fora da amostra',
                                  'conferida' if home == 18 else 'não se aplica'])
    return ''.join('\t'.join(row) + '\n' for row in table)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem a opção -O para validar as provas.')
    result = verify()
    if sys.argv[1:] == ['--tsv']:
        print(result, end='')
    else:
        assert (HERE / 'matriz.tsv').read_text() == result
        print('OK — 48 vitórias assistidas, 24 derrotas sem reforço, 6 retornos, 8 testes de Pallet e 2 repetições conjuntas.')
