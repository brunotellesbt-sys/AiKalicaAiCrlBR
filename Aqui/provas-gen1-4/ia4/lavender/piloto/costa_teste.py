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
from lunar_island import island as build_island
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


def fixture(data, beach=BEACH, *, register=None):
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
    # Extra layout ID lets a real Continue restore the beach without reusing an existing scene.
    p = 0x4EF000
    assert not any(rom[p:0x4F3500])

    def add(blob):
        nonlocal p
        start = p
        p += (len(blob) + 3) & ~3
        assert p <= 0x4F3500
        rom[start : start + len(blob)] = blob
        return start

    layout, l = register_coast(rom, beach, add, struct.pack(f"<{W * H}H", *grid))
    if register is not None:
        # Integrated rehearsal uses the native water table instead of the pilot draw hook.
        assert beach == (96, 6)
        register(rom)
        return rom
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


def register_coast(rom, beach, add, blocks):
    """Append one layout and its reciprocal edge without installing any pilot hooks."""
    W, H = SIZE
    assert len(blocks) == W * H * 2

    def address(off):
        return struct.pack("<I", off + 0x8000000)

    base = header(rom, 90, 0)
    l = ptr(rom, base)
    t = add(blocks)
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
    # Append to a copy of the original group, never overwrite the first
    # map of the next group. Keep the legacy 99.1 pilot reproducible.
    bank = 0x1516C90 + 4 * beach[0]
    first = ptr(rom, bank)
    end = first + 4 * beach[1]
    if (first, end) != {BEACH: (0x1516C8C, 0x1516C90), (96, 6): (0x1516AD0, 0x1516AE8)}[beach]:
        raise ValueError("Unexpected group before beach")
    old = ptr(rom, base + 12)
    assert rom[old] == 1 and struct.unpack_from("<IiBB", rom, ptr(rom, old + 4)) == (
        1,
        1,
        90,
        2,
    )
    group = add(rom[first:end] + address(h))
    put_ptr(rom, bank, group)
    put_ptr(rom, base + 12, link([(1, 1, 90, 2), (2, -7, *beach)]))
    return layout, l


def island(rom):
    # Cave01 has the same 81 blocks as the original Cave13. Use it even
    # after the latter has been reduced to make room for the beach.
    # The sea bank needs sand-backed right edges rather than the opaque faces.
    source = ptr(rom, header(rom, 94, 88))
    assert struct.unpack_from("<II", rom, source) == (33, 33)
    tiles = ptr(rom, source + 12)
    return build_island(ENTRY, lambda x, y: struct.unpack_from("<H", rom, tiles + 2 * (33 * y + x))[0])
