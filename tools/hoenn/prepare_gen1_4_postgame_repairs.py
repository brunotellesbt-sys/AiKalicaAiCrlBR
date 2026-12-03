"""Restore the Galactic prison and S.S. Tidal in the two Gen 1–4 candidates."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import struct

from prepare_frontier_qualifier_access import BASE, encode_message, pointer, sha256
from rom_hacks.remove_hm_walls import bps
from unova.bps import apply

@dataclass(frozen=True)
class PostgameLayout:
    hashes: dict
    map_groups: int
    cell_routine: int
    worker: int
    slateport: int
    lilycove: int
    lilycove_local: int
    lilycove_sailor: int


LAYOUTS = {
    'frontier-qualifier-access': PostgameLayout(
        hashes={
            'Hard': '9147336d422b71751407c4a1acebbee1234de5613d1253afe7116fb3535bcbdb',
            'Normal': '754801cb004dc695a48400cbf4ac372e7779e97827101fe6f8ea10d8d6cef4d0',
        },
        map_groups=0x1516858, cell_routine=0x1751B5, worker=0x3E4F9B,
        slateport=0x2C6473, lilycove=0x2D7A9F,
        lilycove_local=0x3E4B59, lilycove_sailor=0x2D80D7,
    ),
    'phione-frontier': PostgameLayout(
        hashes={
            'Hard': '0dd6f8bdac897b2d2a6db34ce6649ed769a96719afc419b5d62561d804d9ab8e',
            'Normal': '766ba3fb327bdee60172b973dbd7a36ec383470098923e206a088eddd2fa7a76',
        },
        map_groups=0x1516A80, cell_routine=0x175295, worker=0x3E51A5,
        slateport=0x2C662B, lilycove=0x2D7C57,
        lilycove_local=0x3E4D2E, lilycove_sailor=0x2D828F,
    ),
}
FREE_OFFSET = 0x1FFFE00


def build(source, edition, base_layer='frontier-qualifier-access'):
    layout = LAYOUTS[base_layer]
    if sha256(source) != layout.hashes[edition]:
        raise ValueError(f'Unexpected Gen 1–4 {edition} ROM for {base_layer}')
    target = bytearray(source)

    def u32(offset):
        return struct.unpack_from('<I', source, offset)[0]

    def offset_at(offset):
        location = u32(offset) - BASE
        if not 0 <= location < len(source):
            raise ValueError(f'Invalid ROM pointer at {offset:#x}')
        return location

    def map_header(group, number):
        return offset_at(offset_at(layout.map_groups + 4 * group) + 4 * number)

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
            if struct.unpack_from('<hh', source, actor + 4) == (8, 10) and u32(actor + 16) == BASE + layout.worker:
                matches.append(actor)
        if len(matches) != 1 or not source.startswith(signature, handler):
            raise ValueError(f'Unexpected ferry attendant in {group}/{number}')
        change(matches[0] + 16, pointer(layout.worker), pointer(handler))

    # Map backgrounds only load palettes 0–12. Reserve unused secondary slot 12.
    hall = map_header(83, 21)
    tileset = offset_at(offset_at(hall) + 20)
    palettes = offset_at(tileset + 8)
    old_palette = palettes + 15 * 32
    new_palette = palettes + 12 * 32
    prison_palette = source[old_palette:old_palette + 32]
    if not any(prison_palette):
        raise ValueError('Missing Galactic prison palette')
    change(new_palette, bytes(32), prison_palette)
    metatiles = offset_at(tileset + 12)
    for index in range(284 * 8):
        address = metatiles + index * 2
        word, = struct.unpack_from('<H', source, address)
        if word >> 12 == 15:
            if index < 252 * 8:
                raise ValueError('A native ship metatile uses reserved palette 15')
            struct.pack_into('<H', target, address, (word & 0x0FFF) | 0xC000)

    # Run after the map grid is initialized (also after restoring mapView).
    # The Giratina victory retains its immediate cell update and camera redraw.
    hall_scripts = hall + 8
    old_script_table = offset_at(hall_scripts)
    transition = offset_at(old_script_table + 1)
    cells = b'\x23' + pointer(layout.cell_routine)
    transition_entry = b'\x03' + pointer(transition)
    if source[old_script_table:old_script_table + 6] != transition_entry + b'\0':
        raise ValueError('Unexpected Galactic map scripts')
    load_script = FREE_OFFSET + 11
    script_table = transition_entry + b'\x01' + pointer(load_script) + b'\0'
    load = cells + b'\x02'
    change(hall_scripts, pointer(old_script_table), pointer(FREE_OFFSET))
    change(transition, cells, b'\x05' + pointer(transition + 5))

    replace_attendant(9, 9, layout.slateport, bytes.fromhex('6a 5a 2b 5a 0b 06 01')
                      + pointer(layout.slateport + 0x15))
    replace_attendant(13, 10, layout.lilycove, bytes.fromhex('6a 5a 2b 5a 0b 06 00')
                      + pointer(layout.lilycove + 0x54E) + bytes.fromhex('47 d7 02 01 00'))

    # The world captain in Lilycove keeps both menu choices. The local option
    # points players to the native attendant, who runs the boarding animation.
    local = FREE_OFFSET + len(script_table) + len(load)
    directions = b'\x0f\x00' + pointer(local + 9) + b'\x09\x02\x02'
    text = encode_message('The attendant by the ship\nhandles local S.S. TIDAL trips.')
    change(layout.lilycove_local, b'\x6c\x05' + pointer(layout.lilycove_sailor), b'\x6c\x05' + pointer(local))
    extra = script_table + load + directions + text
    change(FREE_OFFSET, b'\xff' * len(extra), extra)
    return bytes(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-dir', type=Path, required=True)
    parser.add_argument('--base-layer', choices=LAYOUTS, default='frontier-qualifier-access')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-dir', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.rom_dir:
        args.rom_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition in LAYOUTS[args.base_layer].hashes:
        name = f'Pokemon-Journey-Gen1-4-{edition}'
        source = (args.base_dir / f'{name}.gba').read_bytes()
        target = build(source, edition, args.base_layer)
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
