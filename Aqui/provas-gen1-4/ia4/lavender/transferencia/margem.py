"""Reconstruct #220 on the campaign and test the two east-shore pixels separately."""

import json
import struct
from collections import Counter
from hashlib import sha256

from transferir import BEACH

# isort: split
from atlas_surf_truth import array_values, decode_atlas
from cavernas import patch
from prepare_atlas_route_pruning import edit_atlas
from prepare_lunar_beach import ORIGIN, POINTS, WIDTH

ARRAYS = {
    "sWorldTiles": (0x915CB8,),
    "sWorldTilemap": (0x9EA918,),
    "sWorldPalette": (0x9048B4, 0x9187F8),
    "sWorldDetailPixels": (0x9098B4, 0x9DABE8),
}
AREA = slice(0x90495C, 0x9098B4)
EAST = {(100, 31): 22, (100, 32): 29}
ZOOM = {(201, 63): 1, (201, 64): 4}


def fmt(key):
    return "<H" if key in ("sWorldTilemap", "sWorldPalette") else "<B"


def header(arrays):
    result = ""
    for key, raw in arrays.items():
        nums = ",".join(str(n) for (n,) in struct.iter_unpack(fmt(key), raw))
        result += key + "[] = {" + nums + "}\n"
    return result


def coast(archive):
    original = {k: archive.read("v12/" + k + ".bin") for k in ARRAYS}
    chart, hashes = edit_atlas(header(original), set(), added=POINTS)
    assert hashes == json.loads(archive.read(".journey-lunar-beach"))["art_sha256"]
    arrays = {}
    for key in ARRAYS:
        values = array_values(chart, key)
        arrays[key] = struct.pack(f"<{len(values)}{fmt(key)[1]}", *values)
        assert len(arrays[key]) == len(original[key])
    return original, arrays


def east(arrays, terrain):
    """Keep all seawater route ink. Require both candidate tiles to be unique."""
    chart = decode_atlas(header(arrays))
    tilemap = struct.unpack("<1024H", arrays["sWorldTilemap"])
    tiles = bytearray(arrays["sWorldTiles"])
    detail = bytearray(arrays["sWorldDetailPixels"])
    sand = [
        (ORIGIN[0] + i % WIDTH, ORIGIN[1] + i // WIDTH)
        for i, (word,) in enumerate(struct.iter_unpack("<H", terrain))
        if word >> 12 == 3 and word != 0x30A9
    ]
    assert len(sand) == 161

    def zoom(x, y):
        return (detail[y * chart.width + x // 2] >> (4 * (x % 2))) & 15

    def sea(scale, read):
        cells = Counter((x // scale, y // scale) for x, y in sand)
        return {p: n for p, n in cells.items() if read(*p) == 1}

    assert sea(8, lambda x, y: chart.pixel((x, y))) == EAST
    assert sea(4, zoom) == ZOOM
    for x, y in EAST:
        index = tilemap[(y // 8 + 3) * 32 + x // 8 + 1]
        if index >= 1024 or sum((n & 1023) == index for n in tilemap) != 1:
            raise ValueError("Shared or flipped east shore")
        assert chart.pixel((x - 1, y)) == 3 and x % 2 == 0
        offset = index * 32 + (y % 8) * 4 + (x % 8) // 2
        tiles[offset] = (tiles[offset] & 0xF0) | 3
    for x, y in ZOOM:
        offset = y * chart.width + x // 2
        assert x % 2 == 1 and detail[offset] == 0x13
        detail[offset] = 0x33
    result = dict(arrays, sWorldTiles=bytes(tiles), sWorldDetailPixels=bytes(detail))
    after = decode_atlas(header(result))
    expected = list(chart.indices)
    for x, y in EAST:
        expected[y * chart.width + x] = 3
    assert list(after.indices) == expected and chart.blue_pixels == after.blue_pixels
    assert not sea(4, zoom)
    return result


def apply_chart(rom, archive, ed):
    """Keep the campaign table and every correction already in it."""
    original, lunar = coast(archive)
    proposed = east(lunar, archive.read("praia.bin"))
    for key, addresses in ARRAYS.items():
        for address in addresses:
            span = slice(address, address + len(original[key]))
            assert rom[span] == original[key]
            rom[span] = proposed[key]

    # The private v13 source predates the campaign's Deoxys and Jirachi moves.
    # Copy just the two new fish records into unused campaign slots.
    private = list(patch.AREA.iter_unpack(archive.read(ed + "/area/locations.bin")))
    slots = list(patch.AREA.iter_unpack(rom[AREA]))
    blank = (0,) * 6
    assert slots.count(blank) == 6
    for dex in (456, 457):
        row = (dex, BEACH[0] * 256 + BEACH[1], 99, 35, 0, 4)
        assert private.count(row) == 1 and row not in slots
        slots[slots.index(blank)] = row
    rom[AREA] = b"".join(patch.AREA.pack(*row) for row in slots)
    return {name: sha256(raw).hexdigest() for name, raw in proposed.items()}


fixture_chart = apply_chart  # Compatibility with the #224 rehearsal.
