"""Finish the 14 Gen 1-4 sanctuary entrances using two local banks on #213."""

import argparse
import json
import struct
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEACH = HERE.parent / "gen1-4-fachadas"
sys.path.insert(0, str(BEACH))
from fachadas import HOOK, STUB, apply, bps, call, caves, header, loader, pointer

HALLS = (*range(10), 11, 13, 15, 17)
ORIGINAL = 0x10B89F0
START, LIMIT = STUB + 128, 0x4EF000
# The pilot coastline starts at LIMIT. Leave both its data and the
# existing Moon-Dream interior / Cerulean / tower migration intact.


def resume():
    rooms = caves()
    # Moon-Dream (83.5) already refreshes in the chained interior routine.
    rooms.update({100 + n: (83, n) for n in HALLS if n != 5})
    return loader(rooms).ljust(128, b"\0")


def blocks(rom, n):
    layout = pointer(rom, header(rom, (83, n)))
    assert struct.unpack_from("<II", rom, layout) == (22, 22)
    grid = struct.unpack_from("<484H", rom, pointer(rom, layout + 12))
    bank = pointer(rom, layout + 20)
    return layout, grid, bank


def piece(rom, bank, tile):
    i = tile & 511
    gfx = struct.unpack_from("<8H", rom, pointer(rom, bank + 12) + 16 * i)
    attr = struct.unpack_from("<H", rom, pointer(rom, bank + 16) + 2 * i)[0]
    return gfx, attr


def putptr(rom, where, value):
    struct.pack_into("<I", rom, where, 0x8000000 + value)


def tint(gfx, color):
    return tuple((v & 4095) | (color << 12) if v else 0 for v in gfx)


def make_bank(rom, numbers, start, end):
    eclipse = numbers == [5]
    source = 0x1FF8F18 if eclipse else ORIGINAL
    gfx, attrs, edge, colors = start + 24, start + 792, start + 888, start + 896
    assert colors + 512 <= end
    rom[start : start + 24] = rom[source : source + 24]
    for offset, dest in [(8, colors), (12, gfx), (16, attrs)]:
        putptr(rom, start + offset, dest)
    palettes = pointer(rom, source + 8)
    rom[colors : colors + 512] = rom[palettes : palettes + 512]
    # The only references to palette 6 here are transparent ladder overlays
    # 239 and 23A. Retain the complete palettes of the other cave maps.
    for k in range(1, 8):
        c = struct.unpack_from("<H", rom, colors + 32 * 11 + 2 * k)[0]
        dim = sum((1 + ((c >> sh) & 31) // 5) << sh for sh in (0, 5, 10))
        struct.pack_into("<H", rom, colors + 32 * 6 + 2 * k, dim)
    indices = {}

    def register(block, art):
        _, attr = piece(rom, source, block)
        key = (art, attr)
        if key not in indices:
            index = len(indices)
            assert index < 48
            indices[key] = index
            struct.pack_into("<8H", rom, gfx + 16 * index, *art)
            struct.pack_into("<H", rom, attrs + 2 * index, attr)
        return (block & ~1023) | 512 | indices[key]

    border = 0x21A if eclipse else 0x211
    for j, t in enumerate((0x33D, 0x33E, 0x33E, 0x33D)):
        block = register(border, tint(piece(rom, ORIGINAL, t)[0], 6))
        struct.pack_into("<H", rom, edge + 2 * j, block)
    floor = tint(piece(rom, ORIGINAL, 0x364)[0], 6)[:4]
    for n in numbers:
        layout, grid, bank = blocks(rom, n)
        assert bank == source
        assert struct.unpack_from("<4H", rom, pointer(rom, layout + 8)) == (border,) * 4
        assert grid[21 * 22 :] == ((0x619 if eclipse else 0x647),) * 22
        assert grid[18 * 22 + 14] == (0x614 if eclipse else 0x783)
        assert grid[19 * 22 + 14] == (0x217 if eclipse else 0x38B)
        for index, block in enumerate(grid):
            if block & 1023 < 512:
                continue
            x, y = index % 22, index // 22
            art = piece(rom, source, block)[0]
            assert all(v >> 12 != 6 or v in (0x6239, 0x623A) for v in art)
            if y == 21:
                cliff = {8: 0x36B, 14: 0x36D}.get(x, 0x36C)
                art = (
                    floor
                    + tint(piece(rom, ORIGINAL, cliff)[0], 11 if 8 <= x <= 14 else 6)[
                        4:
                    ]
                )
            elif x <= 2 or x >= 19:
                art = tint(art, 11 if x in (2, 19) else 6)
            elif x == 14 and y in (18, 19):
                art = art[:4] + tint(art, 7 if eclipse else 9)[4:]
            target = register(block, art)
            struct.pack_into("<H", rom, pointer(rom, layout + 12) + 2 * index, target)
        putptr(rom, layout + 8, edge)
        putptr(rom, layout + 20, start)
    return len(indices)


def transform(data):
    rom = bytearray(data)
    expected = loader(caves()).ljust(128, b"\0")
    if (
        rom[HOOK : HOOK + 4] != call(STUB)
        or rom[STUB:START] != expected
        or any(rom[START:LIMIT])
    ):
        raise ValueError("Unrecognized #213 loader or occupied bank slots")
    common = make_bank(rom, [n for n in HALLS if n != 5], START, 0x4EEA60)
    lunar = make_bank(rom, [5], 0x4EEA60, LIMIT)
    assert (common, lunar) == (27, 29)
    expanded = resume()
    assert len(expanded) == 128
    rom[STUB:START] = expanded
    return bytes(rom)


def build(args, ed):
    base = (args.base / (ed + ".gba")).read_bytes()
    meta = json.loads((BEACH / "manifest.json").read_text())[ed]
    if sha256(base).hexdigest() != meta["parent_sha256"]:
        raise ValueError("Expected #210 " + ed)
    beach = apply((BEACH / (ed + ".bps")).read_bytes(), base)
    assert sha256(beach).hexdigest() == meta["rom_sha256"]
    final = transform(beach)
    patch = bps(base, final)
    assert apply(patch, base) == final
    (args.out / (ed + ".gba")).write_bytes(final)
    (args.out / (ed + ".bps")).write_bytes(patch)
    return {
        "parent_sha256": meta["parent_sha256"],
        "beach_sha256": meta["rom_sha256"],
        "rom_sha256": sha256(final).hexdigest(),
        "bps_sha256": sha256(patch).hexdigest(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    if args.out.resolve() in (args.base.resolve(), HERE):
        p.error("Use separate folders")
    args.out.mkdir(parents=True, exist_ok=True)
    result = {ed: build(args, ed) for ed in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
