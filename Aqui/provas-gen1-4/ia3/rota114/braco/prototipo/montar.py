"""Reproducible campaign delta from the card alignment (#263)."""

from pathlib import Path
from struct import pack, unpack_from
import sys
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path[:0] = [
    str(HERE),
    str(ROOT / "tools/hoenn"),
    str(ROOT / "Aqui/provas-gen1-4/ia3/rota114"),
]
from build_gen1_4_good_rod import map_header, address, sha, apply, bps
from costa import Coast
from terreno import HEIGHT, WIDTH, SEA, RIVER, MOUTH, OFFSET, blocks, marker
from hook import compile_hook, call

BASE = json.loads((ROOT / "mods/hoenn/gen1-4-estojo/manifest.json").read_text())
START, END = 0x4E5E50, 0x4E7000
GPS = 0x9E9D00
ENTRY = 0x4F3900


def assemble(src, ed, code):
    if not __debug__ or sha(src) != BASE[ed]["rom_sha256"]:
        raise ValueError("Expected unmodified #263 parent")
    c = Coast(src)
    w, h = WIDTH, HEIGHT
    out = bytearray(src)
    used = []

    def put(at, old, new):
        if (
            len(old) != len(new)
            or src[at : at + len(old)] != old
            or any(l < at + len(old) and at < r for l, r in used)
        ):
            raise ValueError(hex(at))
        out[at : at + len(old)] = new
        used.append((at, at + len(old)))

    cursor = START

    def add(data):
        nonlocal cursor
        at = cursor
        cursor += (len(data) + 3) & ~3
        if cursor > END:
            raise ValueError("Lunar reserve overflow")
        put(at, bytes(len(data)), data)
        return at

    def ref(at, old, new):
        put(at, address(old), address(new))

    def links(rows):
        a = add(b"".join(pack("<IiBBxx", *r) for r in rows))
        return add(pack("<I", len(rows)) + address(a))

    assert unpack_from("<II", src, 0x16FFE0) == (1903 * 52, 0x084DBC78)
    assert END <= 0x4DBC78 + 1300 * 52
    assert c.layout(92, 74)[3] == [(1, 9, 92, 93), (4, 0, 92, 71), (2, 9, 92, 64)]
    assert c.layout(0, 29)[3] == [(3, 40, 0, 30), (4, 0, 0, 13)]
    river, ocean = (map_header(src, k) for k in (RIVER, SEA))
    rl, sl = c.pointer(river), c.pointer(ocean)
    assert src[rl + 16 : rl + 24] == src[sl + 16 : sl + 24]
    grid = add(pack("<%dH" % (w * h), *blocks()))
    assert grid == START
    border = add(pack("<4H", *([0x1170] * 4)))
    layout = add(
        pack("<II", w, h) + address(border) + address(grid) + src[rl + 16 : rl + 28]
    )
    # Reuse the original layout array, preserving all of its entries.
    # Its immediate successor is an 8-byte warp, not free padding.
    slot = c.pointer(0x9B5EC) + 1833 * 4
    assert slot == 0x4DF3F0
    warp = pack("<hhBbBB", 34, 19, 3, 0, 5, 83)
    assert [m.start() for m in re.finditer(re.escape(address(slot)), src)] == [
        slot + 16
    ]
    ref(slot + 16, slot, add(warp))
    put(slot, warp[:4], address(layout))
    events = add(bytes(20))
    link = links([(4, 0, 0, RIVER), (1, -OFFSET, 92, 74)])
    header = add(
        address(layout)
        + address(events)
        + src[ocean + 8 : ocean + 12]
        + address(link)
        + src[river + 16 : river + 18]
        + pack("<H", 1834)
        + src[river + 20 : river + 28]
    )
    bank = 0x1516C90 + 96 * 4
    former = c.pointer(bank)
    ref(bank, former, add(src[former : former + 28] + address(header)))
    for k, side, offset in ((RIVER, 3, 0), (SEA, 2, OFFSET)):
        at = map_header(src, k) + 12
        ref(
            at,
            c.pointer(at),
            links(c.layout(*divmod(k, 256))[3] + [(side, offset, 96, 7)]),
        )
    put(c.layout(0, 29)[2] + 2 * (18 * 40), pack("<H", 0x15F9), pack("<H", 0x1170))
    # Inherit the native river's rod and water tables (stored owner key + 1).
    owners = c.pointer(0x89F928)
    ref(0x89F928, owners, add(src[owners : owners + 14] + pack("<H", RIVER + 1)))
    put(0x89F92C, pack("<I", 7), pack("<I", 8))
    # The retired copy of the location table still exists after lunar relocation.
    # Verify all six consumers and reject even an unaligned literal into our range.
    stale = 0x9E6FE8
    live = c.pointer(0x17AA0C)
    assert live == 0x4E24C8 and src[stale:0x9EA918] == src[live : live + 0x3930]
    for pos, off in [
        (0x17AA0C, 0),
        (0x17ADFC, 0),
        (0x17AEE8, 0),
        (0x17AF5C, 0),
        (0x17AF68, 2),
        (0x17B17C, 4),
    ]:
        assert c.pointer(pos) == live + off
    points = pack("<%dH" % (w * h), *(marker(x, y) for y in range(h) for x in range(w)))
    assert stale <= GPS < GPS + len(points) <= 0x9EA918
    for m in re.finditer(b"\x9e\x08", src):
        addr = unpack_from("<I", src, m.start() - 2)[0] - 0x8000000
        if GPS <= addr < GPS + len(points):
            raise ValueError(("reference", addr))
    put(GPS, src[GPS : GPS + len(points)], points)
    base = c.pointer(0x17B184)
    table = c.pointer(0x17B180)
    assert base - table == 149 * 12
    gps = add(src[table:base] + pack("<IHHHxx", (GPS - base) // 2, MOUTH, w, h))
    ref(0x17B180, table, gps)
    ref(0x17B178, table + 4, gps + 4)
    put(0x17B07C, pack("<H", 0x2995), pack("<H", 0x2996))
    # Last row of the river mouth. A southward turn, then only horizontal steps.
    [(index,)] = [
        (unpack_from("<I", src, a)[0],)
        for a in range(table, base, 12)
        if unpack_from("<H", src, a + 4)[0] == RIVER
    ]
    put(
        base + 2 * (index + 40 * 18),
        bytes((16, 76, 16, 76, 17, 76)),
        bytes((16, 77, 16, 77, 17, 77)),
    )
    if not code or len(code) > 0x200:
        raise ValueError("hook")
    put(ENTRY, bytes(len(code)), code)
    put(0x151292, call(0x4F3700), call(ENTRY))
    return bytes(out), cursor


def build(folder, out):
    if out.exists():
        raise FileExistsError(out)
    out.mkdir()
    code = compile_hook(START)
    manifest = {}
    for ed in BASE:
        name = "Pokemon-Journey-Gen1-4-" + ed + ".gba"
        src = (folder / name).read_bytes()
        rom, end = assemble(src, ed, code)
        delta = bps(src, rom)
        reverse = bps(rom, src)
        if apply(reverse, rom) != src:
            raise ValueError("reverse BPS")
        (out / (ed + "-263.bps")).write_bytes(reverse)
        assert apply(delta, src) == rom
        print(ed, sha(rom), hex(end), len(code))
        (out / name).write_bytes(rom)
        (out / (ed + ".bps")).write_bytes(delta)
        manifest[ed] = dict(
            parent_sha256=sha(src),
            rom_sha256=sha(rom),
            bps_sha256=sha(delta),
            reverse_sha256=sha(reverse),
            code_sha256=sha(code),
            code_size=len(code),
            end=end,
        )
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def parent(rom, ed):
    row = json.loads((HERE / "manifest.json").read_text())[ed]
    patch = (HERE / (ed + "-263.bps")).read_bytes()
    if sha(rom) != row["rom_sha256"] or sha(patch) != row["reverse_sha256"]:
        raise ValueError("Unexpected mouth edition or reverse patch")
    src = apply(patch, rom)
    if sha(src) != row["parent_sha256"] or sha(src) != BASE[ed]["rom_sha256"]:
        raise ValueError("Wrong #263 image")
    return src


def install(src, ed):
    row = json.loads((HERE / "manifest.json").read_text())[ed]
    patch = (HERE / (ed + ".bps")).read_bytes()
    if sha(src) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError("Wrong campaign or mouth patch")
    rom = apply(patch, src)
    code = rom[ENTRY : ENTRY + row["code_size"]]
    if sha(code) != row["code_sha256"] or sha(rom) != row["rom_sha256"]:
        raise ValueError("Unexpected ROM or ARM code")
    if assemble(src, ed, code) != (rom, row["end"]):
        raise ValueError("Delta differs from the native map recipe")
    return rom


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
