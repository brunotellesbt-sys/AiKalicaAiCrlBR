"""A throwaway landing for the #199 geometry. Never distribute this layout as a patch."""

import json
import struct
import sys
from hashlib import sha256

from cavernas import HERE, MODS, ROOT, assemble, patch, relocate

sys.path[:0] = [
    str(HERE.parent),
    str(HERE.parents[1] / "ginasios"),
    str(ROOT / "tools/hoenn"),
]
from atlas_surf_geometry import rasterize
from build_gen1_4_good_rod import apply
from praia import DOOR, ROUTE, check

header, ptr, put_ptr = patch.header, patch.ptr, patch.put_ptr
BEACH = (99, 1)
# Keep the world door and seam fixed. Add room behind the summit and on
# both sides of the island for the full sand perimeter and the camera.
ORIGIN = (761, 241)
SIZE = (53, 56)
ENTRY = tuple(a - b for a, b in zip(DOOR, ORIGIN, strict=True))


# PR #205 at 6cfb589 already includes AREA and cuts the nine chart points
# that the #199 preflight simulates. Its BPS must not be stacked with #202.
SURF_V12 = {
    "Normal": "49eeadd5be02cf277c85abad3bcb11dceed1e02e90b9acf8bc434fa755f787b4",
    "Hard": "86ac1d6aa82c932b6ceac3a3e47e03c0f461e4cd3db2a6fce505e066e0d75224",
}


def candidate(data, edition):
    # The published fishing and Sevii patch leaves the #205 coastline intact.
    release = json.loads((MODS / "gen1-4-varas-sevii/manifest.json").read_bytes())[edition]
    if release["parent_sha256"] != SURF_V12[edition]:
        raise ValueError("Unexpected Surf parent for the Sevii campaign")
    islands = json.loads((MODS / "gen1-4-fachadas-tutor/manifest.json").read_bytes())[edition]
    if islands["parent_sha256"] != release["rom_sha256"]:
        raise ValueError("Unexpected parent for the cave and tutor campaign")
    if sha256(data).hexdigest() in (SURF_V12[edition], release["rom_sha256"], islands["rom_sha256"]):
        return relocate(fixture(data), BEACH, 0, ENTRY)
    # #202 is a BPS against #200, not a replacement for the existing AREA records.
    folder = MODS / "gen1-4-area-paginas"
    hashes = json.loads((folder / "manifest.json").read_bytes())[edition]
    bps = (folder / f"{edition}.bps").read_bytes()
    assert sha256(data).hexdigest() == hashes["parent_sha256"]
    assert sha256(bps).hexdigest() == hashes["bps_sha256"]
    merged = apply(bps, data)
    assert sha256(merged).hexdigest() == hashes["rom_sha256"]
    assert check(merged)["water_steps_each_way"] == 56
    return relocate(fixture(merged), BEACH, 0, ENTRY)


def fixture(data):
    rom = bytearray(data)
    W, H = SIZE
    left, top = ORIGIN
    assert (W, H, ENTRY) == (53, 56, (34, 19))
    sea = {(x - left, y - top) for x, y in rasterize(ROUTE) if y < top + H} | {
        (x, 23) for x in range(32, 38)
    }
    assert len(sea) == 342
    grid = []
    for y in range(H):
        for x in range(W):
            z = 0x152B
            if (x, y) in sea:
                z = 0x112B
            elif any((x + i, y + j) in sea for i in range(-1, 2) for j in range(-1, 2)):
                z = 0x1643
            grid.append(z)
    sand, rock = island(rom)
    for (x, y), block in {**sand, **rock}.items():
        assert (x, y) not in sea
        grid[y * W + x] = block
    # Extra layout ID lets a real Continue restore 99.1 without reusing an existing scene.
    p = 0x4EF000
    assert not any(rom[p:0x4F3500])

    def add(blob):
        nonlocal p
        start = p
        p += (len(blob) + 3) & ~3
        assert p <= 0x4F3500
        rom[start : start + len(blob)] = blob
        return start

    def address(off):
        return struct.pack("<I", off + 0x8000000)

    base = header(rom, 90, 0)
    l = ptr(rom, base)
    t = add(struct.pack(f"<{W * H}H", *grid))
    layout = add(
        struct.pack("<II", W, H)
        + rom[l + 8 : l + 12]
        + address(t)
        + rom[l + 16 : l + 28]
    )
    table = add(rom[0x1505010 : 0x1505010 + 1832 * 4] + address(layout))
    for off in (0x9B5EC, 0x1A546C, 0x1A6694, 0x1A6D70, 0x1A8190):
        assert ptr(rom, off) == 0x1505010
        put_ptr(rom, off, table)
    warp = add(struct.pack("<HHBBBB", *ENTRY, 3, 0, 5, 83))
    events = add(bytes.fromhex("0001000000000000") + address(warp) + bytes(8))

    def link(links):
        entries = add(b"".join(struct.pack("<IiBBxx", *r) for r in links))
        return add(struct.pack("<I", len(links)) + address(entries))

    connection = link([(1, 7, 90, 0)])
    h = add(
        address(layout)
        + address(events)
        + rom[base + 8 : base + 12]
        + address(connection)
        + rom[base + 16 : base + 18]
        + struct.pack("<H", 1833)
        + rom[base + 20 : base + 28]
    )
    assert ptr(rom, 0x1516C90 + 4 * 99) == 0x1516C8C
    old = ptr(rom, base + 12)
    assert rom[old] == 1 and struct.unpack_from("<IiBB", rom, ptr(rom, old + 4)) == (
        1,
        1,
        90,
        2,
    )
    group = add(rom[0x1516C8C:0x1516C90] + address(h))
    put_ptr(rom, 0x1516C90 + 4 * 99, group)
    put_ptr(rom, base + 12, link([(1, 1, 90, 2), (2, -7, 99, 1)]))
    # Draw only the water beyond Sea000. Never change the 0x3ff cells in
    # the active grid, the physical border API, or the shared graphics.
    primary = ptr(rom, l + 16)
    tiles = ptr(rom, primary + 12) + 16 * 0x12B
    attr = struct.unpack_from("<H", rom, ptr(rom, primary + 16) + 2 * 0x12B)[0]
    assert rom[0x135A44:0x135A54] == bytes.fromhex("01b40248844601bc6047c04679f5fe09")
    source = (HERE / "diagonal.s").read_text()
    source = source.replace("LANDING_LAYOUT", hex(patch.BASE + layout))
    source = source.replace("WATER_TILES", hex(patch.BASE + tiles))
    source = source.replace("WATER_LAYER", str((attr >> 12) & 3))
    put_ptr(rom, 0x135A50, add(assemble(source)) | 1)
    return rom


# Row spans from the north waterline down to the Surf landing.
SHORE = [
    (31, 37),
    (30, 39),
    (28, 40),
    (28, 41),
    (27, 42),
    (27, 42),
    (26, 42),
    (25, 43),
    (25, 43),
    (25, 43),
    (25, 43),
    (26, 43),
    (26, 42),
    (27, 42),
    (29, 41),
    (31, 39),
]


def island(rom):
    land = {(x, y) for y, (lo, hi) in enumerate(SHORE, 7) for x in range(lo, hi + 1)}
    sand = {}
    for x, y in land:
        n, s, w, e = (
            (x + i, y + j) in land for i, j in [(0, -1), (0, 1), (-1, 0), (1, 0)]
        )
        # Outer and inner shoreline corners, all at land elevation.
        if not n:
            block = 0x310C if not w else 0x310E if not e else 0x310D
        elif not s:
            block = 0x311C if not w else 0x311E if not e else 0x311D
        elif not w:
            block = 0x3114
        elif not e:
            block = 0x3116
        else:
            corners = [
                tile
                for dx, dy, tile in [
                    (-1, -1, 0x3125),
                    (1, -1, 0x3126),
                    (-1, 1, 0x312D),
                    (1, 1, 0x312E),
                ]
                if (x + dx, y + dy) not in land
            ]
            assert len(corners) <= 1
            block = corners[0] if corners else 0x3115
        sand[x, y] = block

    # Cave01 has the same 81 blocks as the original Cave13. Use it even
    # after the latter has been reduced to make room for the beach.
    # The sea bank needs sand-backed right edges rather than the opaque faces.
    source = ptr(rom, header(rom, 94, 88))
    assert struct.unpack_from("<II", rom, source) == (33, 33)
    tiles = ptr(rom, source + 12)
    rock = {}
    for dy, half in enumerate([2, 3, 4, 5, 5, 5, 5, 4, 3], -8):
        for dx in range(-half, half + 1):
            tile = struct.unpack_from(
                "<H", rom, tiles + 2 * ((17 + dy) * 33 + 16 + dx)
            )[0]
            if dx == half:
                tile = {0x475: 0x4A2, 0x47D: 0x4AA}.get(tile, tile)
            assert tile == 0x30A9 if (dx, dy) == (0, 0) else tile & 0xC00
            pos = ENTRY[0] + dx, ENTRY[1] + dy
            assert sand.pop(pos) == 0x3115
            rock[pos] = tile
    assert len(rock) == 81
    return sand, rock
