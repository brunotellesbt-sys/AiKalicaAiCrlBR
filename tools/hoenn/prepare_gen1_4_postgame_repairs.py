"""Restore the Galactic prison and S.S. Tidal in the two Gen 1–4 candidates."""
import argparse
import json
from pathlib import Path
import struct

from prepare_frontier_qualifier_access import BASE, encode_message, pointer, sha256
from rom_hacks.remove_hm_walls import bps
from unova.bps import apply

EXPECTED_SHA256 = {
    'Hard': '9147336d422b71751407c4a1acebbee1234de5613d1253afe7116fb3535bcbdb',
    'Normal': '754801cb004dc695a48400cbf4ac372e7779e97827101fe6f8ea10d8d6cef4d0',
}
MAP_GROUPS = 0x1516858
FREE_OFFSET = 0x1FFFE00
PRISON_TILESET = 0x10B7F28
PRISON_TRANSITION = 0x3ED94B
PRISON_CELLS = bytes.fromhex('23 b5 51 17 08')
WORKER = 0x3E4F9B


def build(source, edition):
    if sha256(source) != EXPECTED_SHA256[edition]:
        raise ValueError(f'Unexpected Gen 1–4 {edition} ROM after the Frontier patch')
    target = bytearray(source)

    def u32(offset):
        return struct.unpack_from('<I', source, offset)[0]

    def offset_at(offset):
        location = u32(offset) - BASE
        if not 0 <= location < len(source):
            raise ValueError(f'Invalid ROM pointer at {offset:#x}')
        return location

    def map_header(group, number):
        return offset_at(offset_at(MAP_GROUPS + 4 * group) + 4 * number)

    def change(offset, previous, new):
        if len(previous) != len(new) or source[offset:offset + len(previous)] != previous:
            raise ValueError(f'Unexpected bytes at {offset:#x}')
        target[offset:offset + len(new)] = new

    def replace_attendant(group, number, handler, signature):
        events = offset_at(map_header(group, number) + 4)
        objects = offset_at(events + 4)
        matches = []
        for index in range(source[events]):
            actor = objects + 24 * index
            if struct.unpack_from('<hh', source, actor + 4) == (8, 10) and u32(actor + 16) == BASE + WORKER:
                matches.append(actor)
        if len(matches) != 1 or not source.startswith(signature, handler):
            raise ValueError(f'Unexpected ferry attendant in {group}/{number}')
        change(matches[0] + 16, pointer(WORKER), pointer(handler))

    # Map backgrounds only load palettes 0–12. Reserve unused secondary slot 12.
    palettes = offset_at(PRISON_TILESET + 8)
    old_palette = palettes + 15 * 32
    new_palette = palettes + 12 * 32
    prison_palette = source[old_palette:old_palette + 32]
    if not any(prison_palette):
        raise ValueError('Missing Galactic prison palette')
    change(new_palette, bytes(32), prison_palette)
    metatiles = offset_at(PRISON_TILESET + 12)
    for index in range(284 * 8):
        address = metatiles + index * 2
        word, = struct.unpack_from('<H', source, address)
        if word >> 12 == 15:
            if index < 252 * 8:
                raise ValueError('A native ship metatile uses reserved palette 15')
            struct.pack_into('<H', target, address, (word & 0x0FFF) | 0xC000)

    # Run after the map grid is initialized (also after restoring mapView).
    # The Giratina victory retains its immediate cell update and camera redraw.
    hall_scripts = map_header(83, 21) + 8
    old_script_table = offset_at(hall_scripts)
    transition_entry = b'\x03' + pointer(PRISON_TRANSITION)
    if source[old_script_table:old_script_table + 6] != transition_entry + b'\0':
        raise ValueError('Unexpected Galactic map scripts')
    load_script = FREE_OFFSET + 11
    script_table = transition_entry + b'\x01' + pointer(load_script) + b'\0'
    load = PRISON_CELLS + b'\x02'
    change(hall_scripts, pointer(old_script_table), pointer(FREE_OFFSET))
    change(PRISON_TRANSITION, PRISON_CELLS, b'\x05' + pointer(PRISON_TRANSITION + 5))

    replace_attendant(9, 9, 0x2C6473, bytes.fromhex('6a 5a 2b 5a 0b 06 01 88 64 2c 08'))
    replace_attendant(13, 10, 0x2D7A9F, bytes.fromhex('6a 5a 2b 5a 0b 06 00 ed 7f 2d 08 47 d7 02 01 00'))

    # The world captain in Lilycove keeps both menu choices. The local option
    # points players to the native attendant, who runs the boarding animation.
    local = FREE_OFFSET + len(script_table) + len(load)
    directions = b'\x0f\x00' + pointer(local + 9) + b'\x09\x02\x02'
    text = encode_message('The attendant by the ship\nhandles local S.S. TIDAL trips.')
    change(0x3E4B59, b'\x6c\x05' + pointer(0x2D80D7), b'\x6c\x05' + pointer(local))
    extra = script_table + load + directions + text
    change(FREE_OFFSET, b'\xff' * len(extra), extra)
    return bytes(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-dir', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.rom_dir:
        args.rom_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition in EXPECTED_SHA256:
        name = f'Pokemon-Journey-Gen1-4-{edition}'
        source = (args.base_dir / f'{name}.gba').read_bytes()
        target = build(source, edition)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f'Invalid generated patch for {edition}')
        (args.output / f'{name}.bps').write_bytes(patch)
        if args.rom_dir:
            (args.rom_dir / f'{name}.gba').write_bytes(target)
        manifest[edition] = {
            'source_sha256': sha256(source),
            'rom_sha256': sha256(target),
            'patch_sha256': sha256(patch),
        }
    (args.output / 'builds.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
