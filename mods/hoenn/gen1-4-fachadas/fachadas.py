"""Restore dry paths behind exposed Gen 1–4 cave entrances on the #210 campaign."""

import argparse
import csv
import json
import struct
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGISTER = ROOT / "Aqui/provas-gen1-4/ia3/fechamento/registro.tsv"
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, map_header, pointer

HOOK, PREVIOUS, STUB = 0x151292, 0x4E9F80, 0x4EE400
FACES = {1, 2, 3, 6}
WIDE = {0, 4, 5, 7, 14}
COMPACT = {8, 9, 10, 11, 12, 13, 15, 16, 17}
# Complete formations. Rows are centered on the unchanged door. The first
# five islands have a level beach, the last nine have a narrow northern tip.
FOOT = [
    [0x4A8, 0x4B3, 0x47B, 0x47C, 0x47C, 0x47C, 0x47D, 0x4B2, 0x4AA],
    [0x4A8, 0x479, 0x479, 0x30A9, 0x479, 0x479, 0x4AA],
]
SLOPES = [
    [0x498, 0x499, 0x499, 0x499, 0x49A],
    [0x498, 0x4BB, 0x46B, 0x46C, 0x46D, 0x4BA, 0x49A],
    [0x498, 0x473, 0x471, 0x471, 0x471, 0x471, 0x471, 0x475, 0x49A],
    [0x4A0, 0x47B, 0x4B3, 0x471, 0x471, 0x471, 0x4B2, 0x47D, 0x4A2],
    *FOOT,
]
RIDGES = [
    [0x498, 0x499, 0x499, 0x499, 0x499, 0x499, 0x49A],
    [0x498, 0x4BB, 0x46B, 0x46C, 0x46C, 0x46C, 0x46D, 0x4BA, 0x49A],
    [0x498, 0x473, 0x471, 0x471, 0x471, 0x471, 0x471, 0x471, 0x471, 0x475, 0x49A],
    [0x4A0, 0x47B, 0x4B3, 0x471, 0x471, 0x471, 0x471, 0x471, 0x4B2, 0x47D, 0x4A2],
    [0x4A8, 0x4B3, 0x47B, 0x4B3, 0x471, 0x471, 0x471, 0x4B2, 0x47D, 0x4B2, 0x4AA],
    *FOOT,
]


def caves():
    with REGISTER.open() as src:
        rooms = {
            int(r["mapa"][-2:]): (int(r["grupo"]), int(r["numero"]))
            for r in csv.DictReader(src, delimiter="\t")
            if r["mapa"].startswith("JourneyAtlasCave")
        }
    assert set(rooms) == set(range(18)) == WIDE | COMPACT | FACES
    return rooms


def header(data, room):
    return map_header(data, room[0] * 256 + room[1])


def terrain(data, room):
    h = header(data, room)
    layout = pointer(data, h)
    assert data[layout + 24] == 1 and pointer(data, layout + 16) in (
        0x10B8960,
        0x10B81E0,
    )
    w, hgt = struct.unpack_from("<II", data, layout)
    offset = pointer(data, layout + 12)
    events = pointer(data, h + 4)
    assert data[events + 1 : events + 4] == b"\x01\0\0"
    door = struct.unpack_from("<HHBBBB", data, pointer(data, events + 8))
    grid = {
        (i % w, i // w): t
        for i, t in enumerate(struct.unpack_from(f"<{w * hgt}H", data, offset))
    }
    assert grid[door[:2]] == 0x30A9
    return w, hgt, grid, offset, door


def mountain(grid):
    return {pos for pos, t in grid.items() if t == 0x30A9 or 0x460 <= t <= 0x4BF}


def beach(grid, x, y):
    # Use FRLG shoreline corners according to the adjacent water. Legacy
    # corners in the secondary bank can leave blue slits on dry sand.
    n, s, w, e = [
        grid[x + i, y + j] >> 12 == 1 for i, j in [(0, -1), (0, 1), (-1, 0), (1, 0)]
    ]
    if n:
        return 0x310C if w else 0x310E if e else 0x310D
    if s:
        return 0x311C if w else 0x311E if e else 0x311D
    if w:
        return 0x3114
    if e:
        return 0x3116
    edges = [
        t
        for i, j, t in [
            (-1, -1, 0x3125),
            (1, -1, 0x3126),
            (-1, 1, 0x312D),
            (1, 1, 0x312E),
        ]
        if grid[x + i, y + j] >> 12 == 1
    ]
    assert len(edges) <= 1
    return edges[0] if edges else 0x3115


def update(rom, n, room):
    w, h, grid, offset, door = terrain(rom, room)
    old = mountain(grid)
    assert len(old) == 81
    x, y = door[:2]
    touches_water = any(
        grid[a + i, b + j] >> 12 == 1
        for a, b in old
        for i in (-1, 0, 1)
        for j in (-1, 0, 1)
    )
    assert touches_water == (n not in FACES)
    # Never grow the collision mask or turn a saved Surf tile into land.
    if n in FACES:
        # The original outline already fits. Replace only the five east
        # faces that end in a square of rock instead of transparent sand.
        new = {pos: grid[pos] for pos in old}
        for b in {b for _, b in old}:
            a = max(a for a, row in old if row == b)
            new[a, b] = {0x475: 0x4A2, 0x47D: 0x4AA}.get(grid[a, b], grid[a, b])
    else:
        art = RIDGES if n in WIDE else SLOPES
        new = {
            (x + i, y + j): t
            for j, row in enumerate(art, 1 - len(art))
            for i, t in enumerate(row, -(len(row) // 2))
        }
    assert new.keys() <= old and new[x, y] == 0x30A9
    changes = {}
    for pos, t in grid.items():
        if pos in new:
            target = new[pos]
        elif pos in old or (n in COMPACT and t >> 12 == 3):
            target = beach(grid, *pos)
        else:
            continue
        if t == target:
            continue
        a, b = pos
        assert min(a, b, w - 1 - a, h - 1 - b) >= 8
        assert t >> 12 != 1 and (pos in old or target >> 12 == 3)
        struct.pack_into("<H", rom, offset + 2 * (b * w + a), target)
        changes[pos] = target
    if n in FACES:
        assert len(changes) == 5
    return {
        "map": room,
        "door": door,
        "changed": len(changes),
        "rock": len(new),
        "new_sand": len(old) - len(new),
    }


def call(offset):
    diff = offset - (HOOK + 4)
    assert 0 < diff < 0x400000 and diff % 2 == 0
    return struct.pack("<HH", 0xF000 | (diff >> 12), 0xF800 | ((diff >> 1) & 2047))


def loader(rooms):
    ids = ",".join(str(x) for n in sorted(rooms) for x in rooms[n])
    source = (HERE / "continue.s").read_text().replace("ISLAND_BYTES", ids)
    with tempfile.TemporaryDirectory() as td:
        obj = Path(td) / "resume.o"
        dest = obj.with_suffix(".bin")
        subprocess.run(
            ["arm-none-eabi-as", "-o", obj, "-"], input=source.encode(), check=True
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, dest],
            check=True,
        )
        return dest.read_bytes()


def transform(data):
    rooms = caves()
    rom = bytearray(data)
    report = {n: update(rom, n, rooms[n]) for n in sorted(rooms)}
    code = loader(rooms)
    if (
        rom[HOOK : HOOK + 4] != call(PREVIOUS)
        or len(code) > 128
        or any(rom[STUB : STUB + 128])
    ):
        raise ValueError("Incompatible Continue hook or occupied space")
    rom[STUB : STUB + len(code)] = code
    rom[HOOK : HOOK + 4] = call(STUB)
    return bytes(rom), report


def build(args, ed):
    parent = (args.source / f"{ed}.gba").read_bytes()
    meta = json.loads((HERE.parent / "gen1-4-varas-sevii/manifest.json").read_text())[
        ed
    ]
    if sha256(parent).hexdigest() != meta["rom_sha256"]:
        raise ValueError("Expected #210 " + ed)
    data, report = transform(parent)
    patch = bps(parent, data)
    assert apply(patch, parent) == data
    (args.out / f"{ed}.gba").write_bytes(data)
    (args.out / f"{ed}.bps").write_bytes(patch)
    return {
        "parent_sha256": meta["rom_sha256"],
        "rom_sha256": sha256(data).hexdigest(),
        "bps_sha256": sha256(patch).hexdigest(),
        "islands": report,
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    if args.out.resolve() in (args.source.resolve(), HERE):
        p.error("Use a separate output directory")
    args.out.mkdir(parents=True, exist_ok=True)
    result = {ed: build(args, ed) for ed in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
