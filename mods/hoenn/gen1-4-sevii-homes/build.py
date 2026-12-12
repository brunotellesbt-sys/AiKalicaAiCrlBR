"""Center the seven Sevii family entrances on the working exit tile."""
import argparse
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/hoenn'))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

# Dynamic living room, island, exterior door, original house map.
DOORS = (
    (0x5008, 0x250C, 1, 0x4002),
    (0x5009, 0x250D, 1, 0x4101),
    (0x500A, 0x250E, 4, 0x4205),
    (0x500B, 0x250F, 5, 0x4306),
    (0x500C, 0x2510, 2, 0x4403),
    (0x500D, 0x2512, 2, 0x4503),
    (0x500E, 0x2511, 0, 0x3F00),
)


def warp(data, map_id, index):
    events = pointer(data, map_header(data, map_id) + 4)
    if index >= data[events + 1]:
        raise ValueError(f'Missing door {index} in {map_id:#06x}')
    addr = pointer(data, events + 8) + 8 * index
    x, y, height, target, number, group = struct.unpack_from('<HHBBBB', data, addr)
    return addr, (x, y, height, target, (group << 8) | number)


def fix(data):
    result = bytearray(data)
    for room, city, door, house in DOORS:
        # The street enters warp 0. Only the middle tile supports quick exit.
        if warp(data, city, door)[1][3:] != (0, house):
            raise ValueError(f'Unexpected entrance from {city:#06x}')
        for index, (x, new_x) in enumerate(((5, 4), (4, 5))):
            addr, entry = warp(data, room, index)
            if entry != (x, 8, 3, door, city):
                raise ValueError(f'Unexpected return in {room:#06x}')
            result[addr] = new_x
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Directory of the two #200 ROMs')
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--candidate-roms', type=Path, help='Optional local output for mGBA')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = HERE.parent / 'gen1-4-norman/completa/lavaridge.json'
    expected = json.loads(manifest.read_text())
    area = HERE.parent / 'gen1-4-area-paginas'
    pages = json.loads((area / 'manifest.json').read_text())
    records = {}
    for edition in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        source = (args.base / name).read_bytes()
        if sha(source) != expected[edition]:
            raise ValueError(f'Expected {edition} from #200')
        target = fix(source)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError('BPS round trip failed')
        (args.out / (edition + '.bps')).write_bytes(patch)
        if args.candidate_roms:
            args.candidate_roms.mkdir(parents=True, exist_ok=True)
            path = args.candidate_roms / name
            if path.resolve() == (args.base / name).resolve():
                raise ValueError('Keep the input ROMs separate')
            path.write_bytes(target)
        paged = apply((area / (edition + '.bps')).read_bytes(), source)
        if sha(paged) != pages[edition]['rom_sha256']:
            raise ValueError('Unexpected AREA version')
        records[edition] = dict(parent=sha(source), target=sha(target), bps=sha(patch),
                                with_area=sha(fix(paged)))
    (args.out / 'validation.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
