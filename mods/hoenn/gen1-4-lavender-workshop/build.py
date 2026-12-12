"""Connect the Lavender workshop to the east side of Pokémon Tower 1F, Gen 1–4."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools' / 'hoenn'))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

TOWER, SECOND, WORKSHOP = 0x2358, 0x2359, 0x5402
RESUME, LIMIT = 0x4E9F80, 0x4EA000


def loader(add_tower):
    original = HERE.parent / 'gen1-4-fiery-victory/interiores-continue.s'
    source = original.read_text()
    if add_tower:
        marker = '    cmp r1, #83'
        if source.count(marker) != 1:
            raise ValueError('Unexpected Continue routine')
        source = source.replace(marker, (HERE / 'tower.s').read_text() + marker)
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / 'resume.o'
        code = obj.with_suffix('.bin')
        subprocess.run(['arm-none-eabi-as', '-o', obj, '-'], input=source.encode(), check=True)
        subprocess.run(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', obj, code], check=True)
        return code.read_bytes()


def grid(rom, map_id):
    layout = pointer(rom, map_header(rom, map_id))
    if struct.unpack_from('<II', rom, layout) != (24, 20):
        raise ValueError('Unexpected tower dimensions')
    return pointer(rom, layout + 12), pointer(rom, layout + 20)


def warp(rom, map_id, index):
    events = pointer(rom, map_header(rom, map_id) + 4)
    if index >= rom[events + 1]:
        raise ValueError('Missing warp')
    addr = pointer(rom, events + 8) + index * 8
    return addr, struct.unpack_from('<HHBBBB', rom, addr)


def fix(parent):
    _, target = warp(parent, TOWER, 4)
    if target != (21, 9, 3, 0, 2, 84) or warp(parent, WORKSHOP, 0)[1][3:] != (4, 88, 35):
        raise ValueError('Unexpected Lavender doors')
    floor, bank = grid(parent, TOWER)
    stairs, other = grid(parent, SECOND)
    if bank != other or warp(parent, SECOND, 1)[1][:2] != (18, 10):
        raise ValueError('Incompatible east stairs')
    old, new = loader(False), loader(True)
    if (parent[0x151292:0x151296] != bytes.fromhex('98f375fe') or RESUME + len(new) > LIMIT
            or parent[RESUME:LIMIT] != old.ljust(LIMIT-RESUME, b'\0')):
        raise ValueError('Unexpected Continue layout or occupied space')
    rom = bytearray(parent)
    # Keep the warp and old player coordinates. Complete the landing with the
    # downward staircase from 2F, extending the path and its wall underneath.
    for dy in range(-1, 2):
        start = stairs + 2 * (24*(10+dy) + 18)
        dest = floor + 2 * (24*(9+dy) + 21)
        rom[dest:dest+6] = parent[start:start+6]
    for row, blocks in ((11, (0x32CA, 0x32CA, 0x32CA)), (12, (0x6D2, 0x6D2, 0x6D2))):
        struct.pack_into('<3H', rom, floor + 2*(row*24+21), *blocks)
    rom[RESUME:RESUME+len(new)] = new
    return bytes(rom)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='Gen 1–4 v11 ROM directory')
    parser.add_argument('--out', required=True, type=Path)
    birth = HERE.parent / 'gen1-4-birth-island'
    manifest = json.loads((birth / 'manifest.json').read_text())
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    meta = json.loads((HERE.parent / 'gen1-4-campaign-v11/validation.json').read_text())
    ticket = HERE.parent / 'gen1-4-eon-ticket'
    records = {}
    for ed in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{ed}'
        data = (args.base / (name+'.gba')).read_bytes()
        if sha(data) != meta[ed]['rom_sha256']:
            raise ValueError(f'Expected {ed} v11')
        inputs = {'v11': data, 'eon': apply((ticket / (ed+'.bps')).read_bytes(), data)}
        if sha(inputs['eon']) != json.loads((ticket / 'validation.json').read_text())[ed]['rom_sha256']:
            raise ValueError('Unexpected Eon Ticket version')
        # Birth Island already incorporates Eon Ticket. Both BPS use v11.
        patch = (birth / (name+'.bps')).read_bytes()
        if sha(patch) != manifest[ed]['bps'] or sha(data) != manifest[ed]['parent']:
            raise ValueError('Unexpected Birth Island base or patch')
        inputs['birth'] = apply(patch, data)
        if sha(inputs['birth']) != manifest[ed]['target']:
            raise ValueError('Unexpected Birth Island version')
        recovery = json.loads((ticket / 'recuperacao.json').read_text())[ed]
        delta = (ticket / (ed+'-apos-191.bps')).read_bytes()
        if sha(delta) != recovery['delta_sha256'] or sha(inputs['birth']) != recovery['birth_sha256']:
            raise ValueError('Unexpected Eon recovery delta or base')
        inputs['recovery'] = apply(delta, inputs['birth'])
        if sha(inputs['recovery']) != recovery['rom_sha256']:
            raise ValueError('Unexpected Eon recovery version')
        records[ed] = {}
        for label, raw in inputs.items():
            target = fix(raw)
            patch = bps(raw, target)
            if apply(patch, raw) != target:
                raise ValueError('BPS round trip failed')
            filename = f'{ed}-{label}.bps'
            (args.out / filename).write_bytes(patch)
            records[ed][label] = dict(parent=sha(raw), target=sha(target), patch=filename, bps=sha(patch))
    (args.out / 'validation.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
