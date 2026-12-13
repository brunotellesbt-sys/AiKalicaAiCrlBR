"""Confere os saves, os pares de duelos e a tabela sem executar o emulador."""
from collections import Counter
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[2] / 'mods/hoenn'
sys.path.insert(0, str(HERE.parent / 'progressao-17-22'))
from verificar import check_state, controls, digest, sections, u16


VERSIONS = {215: 'gen1-4-fachadas-tutor', 221: 'gen1-4-escadas-ligas'}
STARTERS = {22: (1, 4, 7), 103: (252, 255, 258)}
TRAINERS = {22: (1085, 1083, 1084), 103: (532, 535, 529)}
HOMES = {22: 2, 103: 18}
HOUSES = {22: ['ViridianCity_House_Frlg', 9, 6], 103: ['OldaleTown_House1', 8, 4]}
TOWNS = {22: ['ViridianCity_Frlg', 26, 27], 103: ['OldaleTown', 6, 17]}
CENTERS = {22: ['ViridianCity_PokemonCenter_1F_Frlg', 7, 4], 103: ['OldaleTown_PokemonCenter_1F', 7, 4]}
TRIGGERS = {22: ['Route22_Frlg', 33, 6], 103: ['Route103', 9, 3]}
MAP_IDS = {'ViridianCity_House_Frlg': (39, 0), 'OldaleTown_House1': (2, 0),
           'ViridianCity_Frlg': (37, 1), 'OldaleTown': (0, 10)}
NAMES = {1: 'Bulbasaur', 4: 'Charmander', 7: 'Squirtle', 16: 'Pidgey', 165: 'Ledyba',
         252: 'Treecko', 255: 'Torchic', 258: 'Mudkip', 313: 'Volbeat', 361: 'Snorunt', 455: 'Carnivine'}
MOVES = {1: 'Pound', 10: 'Scratch', 22: 'Vine Whip', 33: 'Tackle',
         52: 'Ember', 55: 'Water Gun', 633: 'Leafage'}
FOE_MOVES = {1: [437, 188, 80, 412], 4: [311, 126, 315, 214], 7: [323, 264, 58, 57],
             16: [143, 38, 413, 355], 252: [14, 331, 409, 512],
             255: [315, 387, 257, 126], 258: [401, 38, 276, 70]}


def images(z, folder, labels):
    for label in labels:
        data = z.read(f'{folder}/{label}.png')
        assert data[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II', data, 16) == (240, 160)


def read(z, folder, ed, rom, route, choice):
    row = json.loads(z.read(f'{folder}/resultado.json'))
    assert (row['edition'], row['rom']) == (ed, rom)
    assert (row['home'], row['choice']) == (HOMES[route], choice)
    controls(row, 0)
    return row


def profile(state, route, won=False):
    assert state['hero'] == 1 and state['gender'] == 0
    assert state['home'] == HOMES[route] and state['origin'] == int(route == 22)
    assert state['route22'] == (1 + won if route == 22 else 0)
    assert state['route103'] == (won and route == 103)
    assert state['flags'] == [True, True] and state['rods'] == [1]
    assert state['badges'] == [] and state['ports'] == state['meet'] == 0
    assert state['fast'] == 2 and state['ff']


def check_save(raw, state, route, count):
    profile(state, route)
    check_state(raw, state)
    generation, slots, previous = sections(raw)
    assert generation == len(state['party']) == count
    assert all(m['hp'] == m['max_hp'] > 0 for m in state['party'])
    save = b''.join(slots[i][:3968] for i in (1, 2, 3))
    name, x, y = state['map']
    assert struct.unpack_from('<hhBB', save) == (x, y, *MAP_IDS[name])
    assert u16(save, 8600 + 2*0xf7) == state['home']
    assert u16(save, 8600 + 2*0x154) == state['route22']
    assert not save[7728 + 0x82//8] & (1 << (0x82 % 8))
    assert all(save[7728 + f//8] & (1 << (f % 8)) for f in (0xe3, 0x1173))
    key = u16(slots[0], 0xb4)
    assert u16(save, 3856) == 710 and u16(save, 3858) ^ key == 1
    assert u16(save, 4240) == 1 and u16(save, 4242) ^ key == 6-count
    return slots, previous


def saves(z, prefix, ed, rom, route, choice):
    root = prefix + 'inicio'
    row = read(z, root, ed, rom, route, choice)
    images(z, root, ['fast', 'pick', 'saveMenu'])
    raw = z.read(root + '/jogo.sav')
    start = row['start']
    assert digest(raw) == row['input'] and start['map'] == HOUSES[route]
    slots, _ = check_save(raw, start, route, 1)
    assert start['party'][0]['species'] == STARTERS[route][choice]
    assert start['party'][0]['level'] == 5

    root = prefix + 'captura'
    cap = read(z, root, ed, rom, route, choice)
    images(z, root, ['grama', 'selvagem', 'bolas', 'captura', 'centro', 'cura5', 'rua', 'save-real'])
    assert cap['input'] == row['input'] and cap['start'] == start
    assert cap['wild'] == cap['after']['map'] and cap['wild'][0] == TRIGGERS[route][0]
    assert dict(cap['bag'])[1] == 5 and dict(cap['remaining'])[1] == 4
    result = cap['result']
    assert result['map'] == TOWNS[route]
    assert result['party'][0]['species'] == STARTERS[route][choice]
    assert result['party'][0]['level'] >= 5
    assert cap['catch'] == cap['after']['party'][1] == result['party'][1]
    assert NAMES[cap['catch']['species']] + ' was caught' in cap['caught']
    saved = z.read(root + '/jogo.sav')
    assert digest(saved) == cap['output']
    _, prev = check_save(saved, result, route, 2)
    assert prev == slots
    return {'solo': (start, row['input']), 'dupla': (result, cap['output'])}


def verify_run(r, run, route, slot):
    assert run['slot'] == slot and run['choices'] and run['moves']
    controls(run, run['start'])
    for key in ('foe', 'ally', 'fingerprint'):
        assert r[key] == run[key]
    assert len(bytes.fromhex(run['fingerprint'])) == 32
    commands = {t: (n, key) for t, n, key in run['controls']}
    assert run['time'] in commands and run['outcome'] in (1, 2)
    lead = r['ally'][0]['species']
    first = run['choices'][0]
    assert first[1:4] == [0, slot, r['ally'][0]['moves'][slot]] and first[5] == lead
    for frame, turn, pos, move, enemy_move, species in run['choices']:
        assert commands[frame] == (2, 256) and frame < run['time']
        assert pos == (slot if species == lead else 0)
        assert move and any(mon['species'] == species and mon['moves'][pos] == move
                            for team in (r, run['final']) for mon in team['ally'])
    assert ('sent' in run) == any(x[5] != lead for x in run['choices'])
    for frame, turn, actor, move, text in run['moves']:
        assert frame in commands and actor in (0, 1) and ' used ' in text
        assert text.startswith('The opposing ') == bool(actor)
        if actor:
            assert any(move in mon['moves'] for mon in r['foe'])
        else:
            assert any(move == pick[3] for pick in run['choices'])
    won = run['outcome'] == 1
    for side in ('ally', 'foe'):
        final = run['final'][side]
        assert [m['species'] for m in final] == [m['species'] for m in r[side]]
        assert all(0 <= m['hp'] <= m['max_hp'] for m in final)
        assert any(m['hp'] for m in final) == (won if side == 'ally' else not won)
    after = run['after']
    profile(after, route, won)
    assert after['map'] == (TRIGGERS if won else CENTERS)[route]
    for mon, end in zip(after['party'], run['final']['ally'], strict=True):
        assert mon == (end if won else dict(end, hp=end['max_hp']))


def pair(z, folder, r, route, choice, wait, source, version):
    start, save_hash = source
    assert r['wait'] == wait and r['start'] == start and r['input'] == save_hash
    assert r['ally'] == start['party'] and r['trigger'] == TRIGGERS[route]
    assert r['trainer'] == TRAINERS[route][choice]
    assert ('LEAF' if route == 22 else 'MAY') in r['challenge']
    counter = STARTERS[route][(choice+1) % 3]
    assert [mon['species'] for mon in r['foe']] == ([16, counter] if route == 22 else [counter])
    for mon in r['foe']:
        assert mon['moves'] == FOE_MOVES[mon['species']]
        assert mon['hp'] == mon['max_hp'] > 0 and mon['level'] >= 1
    a, b = r['first'], r['third']
    frame, length, _ = r['controls'][-1]
    assert frame + length == r['frame'] == a['start']
    frame, length, _ = a['controls'][-1]
    assert frame + length == b['start']
    # Mesmo instante de confirmação e mesma decisão inicial do adversário.
    assert a['choices'][0][0] - a['start'] == b['choices'][0][0] - b['start']
    assert a['choices'][0][4] == b['choices'][0][4]
    images(z, folder, ['desafio'] + (['continue'] if version == 221 else []))
    for run, tag, slot in ((a, 'a', 0), (b, 'b', 2)):
        verify_run(r, run, route, slot)
        labels = ['escolha', 'golpe', 'fim', 'campo']
        if 'sent' in run:
            labels.append('reserva')
        images(z, folder, [tag + '-' + name for name in labels])


def team(roster):
    return ' + '.join(f"{NAMES[m['species']]} {m['level']}" for m in roster)


def verify():
    versions = {v: json.loads((MODS / name / 'manifest.json').read_text()) for v, name in VERSIONS.items()}
    stats = {v: Counter() for v in VERSIONS}
    table = [['versão', 'edição', 'rota', 'rival', 'treinador', 'equipe', 'adversários',
              'espera_quadro', 'posição_inicial', 'primeiro_golpe_escolhido', 'reserva_entrou',
              'ações_do_jogador_observadas', 'resultado', 'pasta']]
    for ed in ('Normal', 'Hard'):
        base = versions[215][ed]['rom_sha256']
        assert base == versions[221][ed]['parent_sha256']
        with ZipFile(HERE / (ed + '.zip')) as z:
            assert len(z.namelist()) == len(set(z.namelist()))
            for route in (22, 103):
                for choice in range(3):
                    prefix = f'{route}/{choice+1}/'
                    inputs = saves(z, prefix, ed, base, route, choice)
                    for version, delays in ((215, (0, 37, 91)), (221, (0,))):
                        rom = versions[version][ed]['rom_sha256']
                        for kind, source in inputs.items():
                            for wait in delays:
                                folder = f'{prefix}{version}/{kind}/{wait}'
                                r = read(z, folder, ed, rom, route, choice)
                                pair(z, folder, r, route, choice, wait, source, version)
                                tally = stats[version]
                                tally['mudanças'] += int(r['first']['outcome'] != r['third']['outcome'])
                                for run in (r['first'], r['third']):
                                    won = run['outcome'] == 1
                                    tally[kind] += won
                                    tally['vitórias com reserva em campo'] += won and 'sent' in run
                                    if max(m['level'] for m in r['foe']) >= r['ally'][0]['level']:
                                        tally['rival de nível igual ou superior'] += 1
                                        tally['vitórias nesse grupo'] += won
                                    table.append([version, ed, route, 'Leaf' if route == 22 else 'May',
                                                  r['trainer'], team(r['ally']), team(r['foe']), wait,
                                                  run['slot']+1, MOVES[run['choices'][0][3]],
                                                  'sim' if 'sent' in run else 'não',
                                                  sum(m[2] == 0 for m in run['moves']),
                                                  'vitória' if run['outcome'] == 1 else 'derrota', folder])
    return ''.join('\t'.join(map(str, row)) + '\n' for row in table), stats


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para conferir os registros.')
    matrix, counts = verify()
    if sys.argv[1:] == ['--tsv']:
        print(matrix, end='')
    else:
        assert (HERE / 'matriz.tsv').read_text() == matrix
        for version, result in counts.items():
            print(f"#{version} · vitórias solo {result['solo']} · em dupla {result['dupla']} · "
                  f"com a reserva em campo {result['vitórias com reserva em campo']} · "
                  f"pares que mudaram de resultado {result['mudanças']} · "
                  f"vitórias com rival de nível igual ou superior {result['vitórias nesse grupo']}/"
                  f"{result['rival de nível igual ou superior']}")
        print('OK — 24 saves, 12 capturas e 96 pares de duelos das versões #215 e #221.')
