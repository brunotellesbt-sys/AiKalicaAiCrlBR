"""Verify the 166 original grids and the isolated workshop repair on a supported ROM."""
import argparse
import csv
from collections import deque
import json
from pathlib import Path
import struct
from build import HERE, TOWER, RESUME, LIMIT, apply, fix, grid, map_header, pointer, sha


def reachable(rom):
    # Walk up from the entrance without stepping into the original stairs or NPCs.
    floor, _ = grid(rom, TOWER)
    cells = struct.unpack_from('<480H', rom, floor)
    events = pointer(rom, map_header(rom, TOWER)+4)
    people = pointer(rom, events+4)
    blocked = {struct.unpack_from('<HH', rom, people+24*i+4) for i in range(rom[events])}
    blocked.update([(18, 9), (21, 9), (10, 19), (12, 19)])
    queue = deque([(11, 18)])
    seen = set(queue)
    while queue:
        x, y = queue.popleft()
        for pos in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
            a, b = pos
            if not (0 <= a < 24 and 0 <= b < 20) or pos in seen or pos in blocked:
                continue
            if not cells[b*24+a] & 0xc00:
                queue.append(pos)
                seen.add(pos)
    return seen


def check(raw):
    records = json.loads((HERE/'validation.json').read_text())
    parent = sha(raw)
    matches = [(ed, label, meta) for ed, choices in records.items()
               for label, meta in choices.items() if meta['parent'] == parent]
    if len(matches) != 1:
        raise ValueError('Expected an unmodified parent listed in validation.json')
    ed, label, meta = matches[0]
    table = HERE.parents[2] / 'Aqui/ia6-kanto/primeira-rodada/interiores.tsv'
    seen = set()
    with table.open(encoding='utf-8') as fp:
        for row in csv.DictReader(fp, delimiter='\t'):
            key = (int(row['grupo']) << 8) + int(row['numero'])
            header = map_header(raw, key)
            layout = pointer(raw, header)
            w, h = struct.unpack_from('<II', raw, layout)
            first = pointer(raw, layout+12)
            events = pointer(raw, header+4)
            if ((w, h) != (int(row['largura']), int(row['altura']))
                    or sha(raw[first:first+2*w*h]) != row['grade_sha256']
                    or raw[events+1] != int(row['saidas_fixas'])):
                raise ValueError(row['mapa'])
            seen.add(key)
    if len(seen) != 166:
        raise ValueError('Incomplete inventory')
    patch = (HERE / meta['patch']).read_bytes()
    if sha(patch) != meta['bps']:
        raise ValueError('Wrong patch digest')
    result = apply(patch, raw)
    if result != fix(raw) or sha(result) != meta['target']:
        raise ValueError('Compiled repair and BPS do not match')
    restored = bytearray(result)
    restored[RESUME:LIMIT] = raw[RESUME:LIMIT]
    floor, _ = grid(raw, TOWER)
    for y in range(8, 13):
        at = floor + 2*(y*24+21)
        restored[at:at+6] = raw[at:at+6]
    if restored != raw:
        raise ValueError('Unexpected change outside the landing and Continue routine')
    old, new = reachable(raw), reachable(result)
    if (21, 10) in old or (21, 10) not in new or not old <= new:
        raise ValueError('Incorrect approach to the stairs or loss of accessible terrain')
    print(ed, label, '166 grids verified, landing connected', sha(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path, nargs='+')
    for path in parser.parse_args().rom:
        check(path.read_bytes())
