#!/usr/bin/env python3
"""Update the Wishstar clue and both cave titles on the Gen 1–4 campaign with #177."""

import argparse
import json
from pathlib import Path
import struct

from build_gen1_4_good_rod import address, apply, bps, map_header, pointer, sha

MODS = Path(__file__).resolve().parents[2] / 'mods' / 'hoenn'
# #185 at 2dc0ba6, profile 184-interiores (IA 4 at 8074c42).
INTERIORS_AREA = {
    'Normal': '78bbb4086e707bc5c004c81baa0897680c7d0982b946304b0a2cd2d23fe49c8b',
    'Hard': 'e079768bcdf996df6a6aea836b65b8a33312d4c245677456ad3bbf0dc02b5d29',
}
OLD = ('Reports say the ground moved\nagain near ROUTE 112.\f'
       'Eren is looking into it at\nthe WISHSTAR CHAMBER, inside\vFIERY PATH.')
NEW = ('Eren is investigating tremors\nin WISHSTAR CHAMBER.\f'
       'Take the side passage on 1F\nof VICTORY ROAD in HOENN.')


def encode(text):
    # LF, FF and VT stand for a line break, a new page and a scrolling line.
    alphabet = {' ': 0, '.': 0xad, ',': 0xb8, '\n': 0xfe, '\f': 0xfb, '\v': 0xfa}
    for chars, first in [('0123456789', 0xa1), ('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 0xbb),
                         ('abcdefghijklmnopqrstuvwxyz', 0xd5)]:
        alphabet.update({ch: first + i for i, ch in enumerate(chars)})
    return bytes(alphabet[ch] for ch in text) + b'\xff'


def warp(rom, map_id, index):
    events = pointer(rom, map_header(rom, map_id) + 4)
    if index >= rom[events + 1]:
        raise ValueError('Missing Wishstar warp')
    return struct.unpack_from('<HHBBBB', rom, pointer(rom, events + 8) + index * 8)


def title_offset(rom, map_id, section, x, y, name):
    # World-map point shared by the Atlas and the on-entry banner.
    text = encode(name)
    if rom.count(text) != 1:
        raise ValueError(f'Expected a unique {name} label')
    record = struct.pack('<HHBB2x', map_id, section, x, y) + address(rom.index(text))
    if rom.count(record) != 1:
        raise ValueError(f'Unexpected world-map point for {name}')
    return rom.index(record) + 8


def correct(source):
    if (warp(source, 0x182b, 5) != (38, 3, 3, 0, 31, 98)
            or warp(source, 0x621f, 0) != (20, 23, 0, 5, 43, 24)):
        raise ValueError('Wishstar Chamber must already connect to Hoenn Victory Road 1F')
    if (warp(source, 0x180e, 2) != (4, 6, 0, 0, 33, 98)
            or warp(source, 0x6221, 0) != (10, 23, 3, 2, 14, 24)):
        raise ValueError('Heatran must already connect to Fiery Path')
    road = title_offset(source, 0x182b, 0x46, 138, 94, 'MAGMA HEART')
    fiery = title_offset(source, 0x180e, 0x4a, 48, 75, 'WISHSTAR CHAMBER')
    before, after = encode(OLD), encode(NEW)
    if source.count(before) != 1 or len(after) > len(before):
        raise ValueError('Expected one complete message with enough space for the new clue')
    offset = source.index(before)
    # JourneyTitanStory_HarborClue and JourneyTitanStory_FinalNeedsWishstar
    # both load the same string. Keep both scripts and the next message intact.
    load = b'\x0f\x00' + address(offset) + b'\x09\x04'
    if source.count(load) != 2:
        raise ValueError('Expected both the harbor and the ship to reference this text')
    target = bytearray(source)
    target[offset:offset+len(before)] = after.ljust(len(before), b'\xff')
    target[road:road+4] = source[fiery:fiery+4]
    target[fiery:fiery+4] = source[road:road+4]
    return bytes(target), offset, road, fiery


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--campaign', type=Path, help='Both #183 campanha ROMs')
    inputs.add_argument('--interiors-area', type=Path, help='Both #185 ROMs with #184 interiors')
    parser.add_argument('--out', type=Path, required=True, help='BPS and hash manifest')
    parser.add_argument('--candidate-roms', type=Path, help='Optional separate local folder')
    args = parser.parse_args()
    parents = json.loads((MODS / 'gen1-4-rival-team-fix/validation.json').read_text())
    expected = INTERIORS_AREA if args.interiors_area else {
        ed: parents[ed]['campanha']['output_sha256'] for ed in ('Normal', 'Hard')
    }
    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)
    report = {}
    for edition in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        source = ((args.campaign or args.interiors_area) / name).read_bytes()
        if sha(source) != expected[edition]:
            raise ValueError(f'Unexpected {edition} input. Expected SHA-256 {expected[edition]}')
        target, offset, road, fiery = correct(source)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f'BPS round trip failed on {edition}')
        filename = f'{edition}.bps'
        (args.out / filename).write_bytes(patch)
        report[edition] = dict(input_sha256=expected[edition], output_sha256=sha(target), patch=filename,
                               patch_sha256=sha(patch), text_offset=hex(offset),
                               text_capacity=len(encode(OLD)), text_size=len(encode(NEW)),
                               title_pointers={'VictoryRoad_1F': hex(road), 'FieryPath': hex(fiery)})
        if args.candidate_roms:
            with (args.candidate_roms / name).open('xb') as output:
                output.write(target)
    (args.out / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
