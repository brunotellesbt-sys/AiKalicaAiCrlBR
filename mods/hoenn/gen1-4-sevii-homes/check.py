"""Check the two Sevii BPS deltas and compatibility with AREA on the same base."""
import argparse
import json
from pathlib import Path
import struct

from build import HERE, DOORS, apply, fix, sha, warp, pointer, map_header


def check_mat(data, room):
    # FRLG layout and metatile attributes in the actual ROM.
    layout = pointer(data, map_header(data, room))
    assert struct.unpack_from('<II', data, layout) == (13, 10)
    grid = pointer(data, layout + 12)
    attributes = pointer(data, pointer(data, layout + 16) + 16)
    assert struct.unpack_from('<3H', data, grid + 2 * (8 * 13 + 3)) == (0x3012, 0x3013, 0x3014)
    assert struct.unpack_from('<3I', data, attributes + 4 * 0x12) == (0x20000000, 0x20000065, 0x20000000)


def check(base, edition, record, area, other):
    source = (base / f'Pokemon-Journey-Gen1-4-{edition}.gba').read_bytes()
    delta = (HERE / (edition + '.bps')).read_bytes()
    page = (area / (edition + '.bps')).read_bytes()
    assert sha(delta) == record['bps'] and sha(page) == other['bps_sha256']
    assert sha(source) == record['parent'] == other['parent_sha256']
    result = apply(delta, source)
    paged = apply(page, source)
    assert result == fix(source) and sha(result) == record['target']
    assert sha(paged) == other['rom_sha256']
    assert len(source) == len(result) == len(paged)
    edits = set()
    for room, city, door, _ in DOORS:
        check_mat(result, room)
        check_mat(paged, room)
        for index in (0, 1):
            addr, actual = warp(result, room, index)
            assert actual == (4 + index, 8, 3, door, city)
            assert actual == warp(source, room, 1 - index)[1]
            edits.add(addr)
    assert len(edits) == 14
    assert {i for i, (a, b) in enumerate(zip(source, result)) if a != b} == edits
    # Apply the changed bytes to the other target without stacking BPS files.
    combined = bytearray(paged)
    for i in edits:
        assert paged[i] == source[i]
        combined[i] = result[i]
    assert combined == fix(paged) and sha(combined) == record['with_area']
    print(edition, '14 bytes OK, SHA-256 with AREA', sha(combined))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    args = parser.parse_args()
    records = json.loads((HERE / 'validation.json').read_text())
    area = HERE.parent / 'gen1-4-area-paginas'
    other = json.loads((area / 'manifest.json').read_text())
    for edition in ('Normal', 'Hard'):
        check(args.base, edition, records[edition], area, other[edition])
