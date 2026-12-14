"""Join the foam on the two northern slopes of nine Gen 1–4 islands."""

import argparse
import json
import struct
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / "gen1-4-golpes-iniciais/rivais"
sys.path.insert(0, str(HERE.parent / "gen1-4-fachadas"))
from fachadas import FACES, WIDE, apply, beach, bps, caves, header, pointer, terrain

ISLANDS = sorted(FACES | WIDE)
EDITIONS = ("Normal", "Hard")
SAND = 0x3115
NW, NE = 0x3125, 0x3126


def digest(data):
    return sha256(data).hexdigest()


def attribute(data, room, tile):
    layout = pointer(data, header(data, room))
    bank = pointer(data, layout + 16)
    if data[layout + 24] != 1 or bank != 0x10B8960:
        raise ValueError(("Unexpected FRLG primary bank", room))
    # FRLG stores 640 primary attributes as 32-bit words.
    return struct.unpack_from("<I", data, pointer(data, bank + 16) + 4 * (tile & 1023))[
        0
    ]


def transform(source):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    result = bytearray(source)
    rooms = caves()
    for n in ISLANDS:
        room = rooms[n]
        w, h, grid, start, _ = terrain(source, room)
        if (w, h) != (33, 33) or {
            attribute(source, room, t) for t in (SAND, NW, NE)
        } != {0x21}:
            raise ValueError(("Unexpected layout or sand behavior", room))
        counts = {NW: 0, NE: 0}
        for (x, y), old in grid.items():
            if old != SAND:
                continue
            tile = beach(grid, x, y)
            if tile in counts:
                where = start + 2 * (y * w + x)
                struct.pack_into("<H", result, where, tile)
                counts[tile] += 1
        if counts != {NW: 3, NE: 3}:
            raise ValueError(("Unexpected northern beach", room, counts))
    return bytes(result)


def install(source, edition):
    meta = json.loads((HERE / "manifest.json").read_bytes())[edition]
    base = json.loads((PARENT / "manifest.json").read_bytes())[edition]
    patch = (HERE / f"{edition}.bps").read_bytes()
    if not digest(source) == meta["parent_sha256"] == base["rom_sha256"]:
        raise ValueError(f"Unexpected parent for {edition}")
    if digest(patch) != meta["bps_sha256"]:
        raise ValueError(f"Unexpected BPS for {edition}")
    data = apply(patch, source)
    if digest(data) != meta["rom_sha256"] or data != transform(source):
        raise ValueError(f"Unexpected changes to {edition}")
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    if args.parent.resolve() == args.out.resolve():
        p.error("Use a separate output directory")
    args.out.mkdir(exist_ok=True, parents=True)
    entries = json.loads((PARENT / "manifest.json").read_bytes())
    records = {}
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (args.parent / name).read_bytes()
        if digest(source) != entries[ed]["rom_sha256"]:
            raise ValueError(f"Expected #228 {ed}")
        data = transform(source)
        patch = bps(source, data)
        assert apply(patch, source) == data
        assert sum(a != b for a, b in zip(data, source, strict=True)) == 54
        records[ed] = {
            "parent_sha256": digest(source),
            "rom_sha256": digest(data),
            "bps_sha256": digest(patch),
        }
        (args.out / f"{ed}.bps").write_bytes(patch)
        (args.out / name).write_bytes(data)
    (args.out / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
