"""Check the mGBA generator, matched first battles and BPS metadata without ROMs."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from gerar import INDICES
from partidas import digest, party

HERE = Path(__file__).resolve().parent
MODS = HERE.parents[2] / 'mods/hoenn'
PATCH = MODS / 'gen1-4-rivais-golpes'
OLD = HERE.parent / 'iniciais'
sys.path.insert(0, str(OLD))
from conferir import (FOE_MOVES, MOVES, STARTERS, TRAINERS, TRIGGERS, images, read, saves,
                      team, verify_run)

JOINT = {
    'Normal': '55e184bac2fd90ab54fc4386e9a0c550ea1e87fc38b6419f5d3b72b85453f1c6',
    'Hard': '71ee12750b44558ef5b1a33c829922124ffd59967cbeb42d2d88408f68e52ef5',
}
REF = json.loads((HERE / 'referencia.json').read_bytes())


def budget(index):
    # Grouped independently of the C switch, in the order of story_rivals.c.
    if 1300 <= index < 1316:
        return (index - 1300) % 4
    trainer = index - 1903
    for stage, group in enumerate((range(1080, 1086), range(1086, 1089),
                                   range(1180, 1183), range(1183, 1186))):
        if trainer in group:
            return stage
    if 520 <= trainer <= 537:
        return (0, 2, 3)[(trainer-520) % 3]
    return 1 if trainer in (592, 593, 599, 600, 768, 769) else 4


def compare(before, after, index):
    old, new = party(before), party(after)
    limit = budget(index)
    if limit == 4:
        assert before == after, index
    for prev, cur in zip(old, new, strict=True):
        sid, level, moves, points, fingerprint = cur
        assert prev[4] == fingerprint and prev[:2] == cur[:2], (index, sid, level)
        assert [REF[str(move)] for move in moves] == points
        if limit == 4:
            continue
        natural = REF[f'{sid}/{level}']
        expected = natural
        if limit:
            pool = prev[2][:limit] + natural[::-1]
            unique = list(dict.fromkeys(move for move in pool if move))
            expected = (unique + [0]*4)[:4]
        assert moves == expected and moves[0] and points[0], (index, sid, level, moves, expected)
    return new


def generated(z, hashes):
    by_side = {}
    for side in ('base', 'patch', 'joint'):
        data = json.loads(gzip.decompress(z.read(side + '.json.gz')))
        assert data['rom'] == hashes[side]
        assert [(level, index) for level, index, _ in data['cases']] == [
            (level, index) for level in (5, 40) for index in INDICES]
        by_side[side] = {(level, index): bytes.fromhex(raw) for level, index, raw in data['cases']}
    assert by_side['joint'] == by_side['patch']
    assert len(INDICES) == 157 and sum(budget(i) < 4 for i in INDICES) == 55
    for key, before in by_side['base'].items():
        after = by_side['patch'][key]
        compare(before, after, key[1])
        assert (before != after) == (budget(key[1]) < 4)


def duel(z, folder, ed, hashes, route, choice, source, code):
    start, save = source
    runs = {}
    for side in ('base', 'patch'):
        path = folder + '/' + side
        row = read(z, path, ed, hashes[side], route, choice)
        runs[side] = row
        assert row['start'] == start and row['ally'] == start['party'] and row['input'] == save
        assert row['trainer'] == TRAINERS[route][choice] and row['trigger'] == TRIGGERS[route]
        assert ('LEAF' if route == 22 else 'MAY') in row['challenge']
        assert row['rng'][1:] == [1, row['frame'], 0] and row['code'] == code
        t, n, _ = row['controls'][-1]
        a, b = row['first'], row['third']
        assert t+n == row['frame'] == a['start']
        t, n, _ = a['controls'][-1]
        assert b['start'] == t+n
        assert a['choices'][0][0] - a['start'] == b['choices'][0][0] - b['start']
        assert a['choices'][0][4] == b['choices'][0][4]
        counter = STARTERS[route][(choice+1) % 3]
        assert [m['species'] for m in row['foe']] == ([16, counter] if route == 22 else [counter])
        raw = bytes.fromhex(row['party_bytes'])
        for mon, actual in zip(row['foe'], party(raw), strict=True):
            assert (mon['species'], mon['level'], mon['moves']) == actual[:3]
            assert mon['hp'] == mon['max_hp'] > 0
            if side == 'base':
                assert mon['moves'] == FOE_MOVES[mon['species']]
        images(z, path, ['desafio'])
        for mode, tag, pos in ((a, 'a', 0), (b, 'b', 2)):
            verify_run(row, mode, route, pos)
            labels = ['escolha', 'golpe', 'fim', 'campo']
            if 'sent' in mode:
                labels.append('reserva')
            images(z, path, [tag + '-' + label for label in labels])
    for field in ('rng', 'controls', 'challenge', 'trigger', 'trainer', 'start'):
        assert runs['base'][field] == runs['patch'][field], (folder, field)
    compare(bytes.fromhex(runs['base']['party_bytes']), bytes.fromhex(runs['patch']['party_bytes']),
            1903 + runs['patch']['trainer'])
    return runs


def verify():
    active = json.loads((PATCH / 'manifest.json').read_bytes())
    parent = json.loads((MODS / 'gen1-4-escadas-ligas/manifest.json').read_bytes())
    original = json.loads((MODS / 'gen1-4-fachadas-tutor/manifest.json').read_bytes())
    records = [['edição', 'rota', 'equipe', 'rival', 'adversários', 'golpe inicial',
                'atuou antes', 'atuou depois', 'resultado antes', 'resultado depois', 'semente', 'pasta']]
    totals = Counter()
    for e, ed in enumerate(('Normal', 'Hard')):
        assert active[ed]['parent_sha256'] == parent[ed]['rom_sha256']
        assert digest((PATCH / (ed+'.bps')).read_bytes()) == active[ed]['bps_sha256']
        hashes = dict(base=parent[ed]['rom_sha256'], patch=active[ed]['rom_sha256'], joint=JOINT[ed])
        with ZipFile(HERE / (ed+'.zip')) as z, ZipFile(OLD / (ed+'.zip')) as old:
            assert len(z.namelist()) == len(set(z.namelist()))
            generated(z, hashes)
            for reg, route in enumerate((22, 103)):
                for j in range(3):
                    prefix = f'{route}/{j+1}/'
                    profiles = saves(old, prefix, ed, original[ed]['rom_sha256'], route, j)
                    for k, kind in enumerate(('solo', 'dupla')):
                        folder = prefix + kind
                        code = 0x6100 + 8*j + 4*k + 2*reg + e
                        runs = duel(z, folder, ed, hashes, route, j, profiles[kind], code)
                        before = runs['base']
                        for key in ('first', 'third'):
                            actions, outcomes = [], []
                            for side in ('base', 'patch'):
                                trial = runs[side][key]
                                acted = any(m[2] == 0 for m in trial['moves'])
                                won = trial['outcome'] == 1
                                actions.append('sim' if acted else 'não')
                                outcomes.append('vitória' if won else 'derrota')
                                totals[side, 'agiu'] += acted
                                totals[side, 'venceu'] += won
                            records.append([ed, route, team(before['ally']), 'Leaf' if route == 22 else 'May',
                                            team(before['foe']), MOVES[before[key]['choices'][0][3]],
                                            *actions, *outcomes, code, folder])
    return ''.join('\t'.join(map(str, line)) + '\n' for line in records), totals


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    text, totals = verify()
    if sys.argv[1:] == ['--tsv']:
        print(text, end='')
    else:
        assert text == (HERE / 'duelos.tsv').read_text()
        for side in ('base', 'patch'):
            print(side, '· agiu', totals[side, 'agiu'], 'de 48 · venceu', totals[side, 'venceu'], 'de 48')
        print('OK — 96 duelos e 628 comparações do gerador, incluindo a composição com #223 e #224.')
