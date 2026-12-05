"""Point the #155 debugger symbols at the active #158 tables and native code."""
import struct
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / 'tools/hoenn'), str(HERE.parent / 'gen1-4-joint')]
from atlas_campaign_gen1_4 import BASE, BACKGROUND, CODE, MOVES, TILES
from elf import TEMPLATE, headers, reference_elf


def build_elf(rom):
    data = reference_elf(TEMPLATE.read_bytes(), rom)
    _, _, sections, _ = headers(data)
    symbols, = [s for s in sections if s[1] == 2]
    strings = sections[symbols[6]]
    names = data[strings[4]:strings[4] + strings[5]]
    moved = {b'sWorldTiles': (TILES, 9088), b'sAtlasBackground': (BACKGROUND, 27240),
             b'sJourneyPrunedRouteMoves': (MOVES, 19020), b'JourneyPrunedRouteMove': (CODE+1, 124),
             b'CopyPartyAndObjectsFromSave': (0x1fe397d, 2412), b'JourneyAtlasBackground': (0x1fe42e9, 152)}
    counts = dict.fromkeys(moved, 0)
    for pos in range(symbols[4], symbols[4] + symbols[5], symbols[9]):
        offset, = struct.unpack_from('<I', data, pos)
        name = names[offset:names.index(0, offset)]
        if bytes(name) in moved:
            name = bytes(name)
            address, size = moved[name]
            struct.pack_into('<II', data, pos + 4, BASE + address, size)
            struct.pack_into('<H', data, pos + 14, len(sections) - 1)
            counts[name] += 1
    if counts != {key: 2 if key == b'sWorldTiles' else 1 for key in moved}:
        raise ValueError(f'Unexpected symbols in the #155 ELF: {counts}')
    return data
