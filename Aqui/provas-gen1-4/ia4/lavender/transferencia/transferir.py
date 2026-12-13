"""Bind Moon-Dream and Gratitude to the registered 96.6 coast of Gen 1–4."""

import struct
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "piloto"))
from cavernas import GARDEN, HALL, ISLAND, patch, relocate
from costa_teste import ENTRY, SIZE

BEACH = (96, 6)
SEA = (90, 0)
TERRAIN_SHA = "32fa55ab62bae3fe128a44fc793ace182c1acf0d200deb0b719b7a91e745f4bb"


def links(data, room):
    connection = patch.ptr(data, patch.header(data, *room) + 12)
    count = struct.unpack_from("<I", data, connection)[0]
    if count not in (1, 2):
        raise ValueError(("Unexpected link count", room))
    start = patch.ptr(data, connection + 4)
    return [struct.unpack_from("<IiBB", data, start + 12 * n) for n in range(count)]


def door(data, room):
    return struct.unpack_from("<HHBBBB", data, patch.entrance(data, *room, 0))


def attach(data):
    """Accept only the registered beach with the original campaign doors."""
    if not __debug__:
        raise ValueError("Enable assertions when running the Gen 1–4 campaign checks")
    if links(data, SEA) != [(1, 1, 90, 2), (2, -7, *BEACH)] or links(data, BEACH) != [
        (1, 7, *SEA)
    ]:
        raise ValueError("Expected a reciprocal Sea000/96.6 crossing")
    header = patch.header(data, *BEACH)
    layout = patch.ptr(data, header)
    start = patch.ptr(data, layout + 12)
    size = SIZE[0] * SIZE[1] * 2
    if (
        struct.unpack_from("<H", data, header + 18)[0] != 1833
        or patch.ptr(data, patch.ptr(data, 0x1A8190) + 1832 * 4) != layout
        or struct.unpack_from("<II", data, layout) != SIZE
        or sha256(data[start : start + size]).hexdigest() != TERRAIN_SHA
        or data[patch.ptr(data, header + 4) + 1] != 1
        or data[header + 20] != 209
    ):
        raise ValueError("Unexpected Moon-Dream terrain or entrance")
    original = {
        BEACH: (*ENTRY, 3, 0, 5, 83),
        HALL: (14, 19, 0, 0, 36, 92),
        ISLAND: (20, 17, 3, 0, 5, 83),
        GARDEN: (5, 4, 3, 8, 72, 35),
    }
    for room, warp in original.items():
        if door(data, room) != warp:
            raise ValueError(("Unexpected door or temporary exit", room))
    rom = relocate(bytearray(data), BEACH, 0, ENTRY)
    for a, b in [(BEACH, HALL), (ISLAND, GARDEN)]:
        for src, dst in [(a, b), (b, a)]:
            if door(rom, src) != (*original[src][:3], 0, dst[1], dst[0]):
                raise ValueError(("Broken return", src))
    return bytes(rom)
