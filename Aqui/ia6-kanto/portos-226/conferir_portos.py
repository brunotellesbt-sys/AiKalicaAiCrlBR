"""Audit the four port orders using #226 batteries, mGBA records and both downloads."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOVES = HERE.parent / 'golpes-rivais'
sys.path[:0] = [str(MOVES), str(HERE.parent / 'progressao-17-22')]
from partidas import digest, initial, party, pp
from verificar import check_battle, check_state, controls, manifest, sections

# Protagonista, origem, primeiro ID do terceiro rival, índice do ginásio, portos.
CASES = {
    'Red': (1, 1, 1312, 20, [0, 1, 2, 3]),
    'Leaf': (2, 1, 1308, 20, [1, 0, 3, 2]),
    'Brendan': (3, 0, 1304, 19, [2, 3, 1, 0]),
    'May': (4, 0, 1300, 19, [3, 2, 0, 1]),
}
SITES = manifest('third-rival')['sites']
GYMS = manifest('third-rival-gates')['gyms']


def moves(rom, battle, reference, stage):
    actual = party(bytes.fromhex(battle['party_bytes']))
    for mon, row, old in zip(actual, battle['opponent'], reference, strict=True):
        sid, level, slots, points, _ = mon
        assert sid == old[0] == row['species'] and level == row['level']
        natural = initial(rom, sid, level)
        if stage:
            pool = old[2][:stage] + natural[::-1]
            expected = (list(dict.fromkeys(x for x in pool if x)) + [0]*4)[:4]
        else:
            expected = natural
        assert row['moves'] == slots == expected and slots[0]
        assert points == [pp(rom, move) for move in slots]
    return len(actual)


def route(z, hero, rows, rom, reference):
    player, region, first, gate, order = CASES[hero]
    gym = GYMS[gate]
    raw = z.read(hero + '/inicio.sav')
    mask = total = 0
    seen = set()

    def step(key):
        nonlocal raw
        assert key not in seen
        seen.add(key)
        row = rows[key]
        assert row['input'] == digest(raw)
        controls(row)
        a, b = row['start'], row['end']
        check_state(raw, a)
        assert (a['hero'], a['origin'], a['ports']) == (player, region, mask)
        assert len(a['badges']) == 17 and gate not in a['badges']
        assert a['meet'] == a['porygon'] == 0
        assert all(a[k] == b[k] for k in ('badges', 'meet', 'porygon', 'hero', 'origin'))
        if 'output' in row:
            updated = z.read(f'{hero}/{key}.sav')
            assert digest(updated) == row['output']
            old_gen, old, _ = sections(raw)
            generation, _, previous = sections(updated)
            assert generation == old_gen + 1 and previous == old
            raw = updated
        check_state(raw, b)
        return row, a, b

    def image(name):
        assert z.read(f'{hero}/{name}.png').startswith(b'\x89PNG\r\n\x1a\n')

    for stage in range(5):
        row, a, b = step(f'{stage}-porta')
        image(f'{stage}-porta')
        x, y = gym['entrance']
        assert a['map'] == [gym['city'], x, y+1]
        assert row['blocked'] is (stage < 4)
        if stage == 4:
            assert mask == 0x6D4F and b['map'][0] == gym['room']
            break
        assert b['map'] == a['map'] and row['hint'] == ('a5ff', 'a4ff', 'a3ff', 'a2ff')[stage]
        if stage:
            _, _, b = step(f'{stage}-cura')
            assert all(m['hp'] == m['max_hp'] for m in b['party'])
        site = SITES[order[stage]]
        row, a, b = step(f'{stage}-duelo')
        assert a['map'] == [site['map'], *site['approach']]
        assert check_battle(row, first + stage, (2, 2, 3, 4)[stage])
        total += moves(rom, row['battle'], reference[first + stage], stage)
        mask |= 0x6D40 | 1 << order[stage]
        assert b['ports'] == mask
        restart = row['reload']
        assert restart['continued'] == b and restart['input'] == row['output']
        controls(restart, 0)
        image(f'{stage}-duelo-luta')
        image(f'{stage}-duelo-continue')
        repeat, start, end = step(f'{stage}-volta')
        assert start == end and start['map'] == a['map']
        assert len(repeat['observed']) == 12
        assert all(cb == 0x081A7A30 and not flags & 8 for cb, flags in repeat['observed'])
    assert set(rows) == seen
    return total


def verify(ed, folder):
    rom = (folder / f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
    source = ROOT / 'mods/hoenn/gen1-4-rivais-golpes/manifest.json'
    expected = json.loads(source.read_bytes())[ed]['rom_sha256']
    assert digest(rom) == expected, 'Use as ROMs do #226 para repetir esta prova histórica'
    with ZipFile(MOVES / (ed+'.zip')) as previous:
        fixed = json.loads(gzip.decompress(previous.read('base.json.gz')))['cases']
        reference = {i: party(bytes.fromhex(data)) for level, i, data in fixed if level == 40}
    with ZipFile(HERE / (ed+'.zip')) as z:
        proof = json.loads(z.read('mgba.json'))
        assert proof['rom'] == expected and set(proof['cases']) == set(CASES)
        assert sum(route(z, hero, rows, rom, reference)
                   for hero, rows in proof['cases'].items()) == 44
    print(ed, '· 16 duelos e retomadas, 44 repertórios, 16 revisitas, 20 verificações de porta')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roms', type=Path, default=ROOT / 'roms')
    folder = parser.parse_args().roms
    for edition in ('Normal', 'Hard'):
        verify(edition, folder)
