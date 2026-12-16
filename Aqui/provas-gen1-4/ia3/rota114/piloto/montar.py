"""Private estuary experiment on #257. Run from repository root."""

from pathlib import Path
import sys
from struct import pack
from hashlib import sha256
import json
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from costa import Coast, routes
from build_gen1_4_good_rod import pointer, map_header, address
from foz import SIZE, estuary, marker
from hooks import compile_hook, compile_corner, call

ROOT = Path(__file__).resolve().parents[5]
PARENT = {
    "Normal": "290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee",
    "Hard": "10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda",
}
PILOT = {
    "Normal": "9977a49a2f2d19e1386c0a8beff84060ded34756b69a3530e1a247e70563bbf6",
    "Hard": "0d600f0a80f62b1499a9bcf352851fc698676944b501f649c4f7408a71c39674",
}


def patch(source, edition):
    if not __debug__ or sha256(source).hexdigest() != PARENT[edition]:
        raise ValueError("Expected the exact #257 parent for " + edition)

    c = Coast(source)
    buf = bytearray(source)
    w = h = SIZE

    def setat(pos, old, data):
        if source[pos : pos + len(old)] != old or len(old) != len(data):
            raise ValueError(hex(pos))
        buf[pos : pos + len(data)] = data

    def ref(pos, old, target):
        setat(pos, address(old), address(target))

    def add(data):
        nonlocal at
        start = at
        at += (len(data) + 3) & ~3
        if at > limit:
            raise ValueError("storage")
        buf[start : start + len(data)] = data
        return start

    def links(rows):
        arr = add(b"".join(pack("<IiBBxx", *row) for row in rows))
        return add(pack("<I", len(rows)) + address(arr))

    # Compare the two historical arrays with their relocated copies before
    # staging the experiment. Public packaging must use an audited allocator.
    at, limit = 0x9E6FE8, 0x9EA918
    if source[at:limit] != source[0x4E24C8 : 0x4E24C8 + limit - at]:
        raise ValueError("points")
    if source[0x1505010 : 0x1505010 + 7328] != source[0x4DD74C : 0x4DD74C + 7328]:
        raise ValueError("layouts")
    cells = estuary(c)
    terrain = add(pack("<%dH" % len(cells), *cells))
    river = map_header(source, 29)
    other = map_header(source, 30)
    ocean = map_header(source, 0x5F43)
    layout = pointer(source, river)
    assert (
        source[layout + 16 : layout + 24]
        == source[pointer(source, other) + 16 : pointer(source, other) + 24]
    )
    new_layout = add(
        pack("<II", w, h)
        + source[pointer(source, other) + 8 : pointer(source, other) + 12]
        + address(terrain)
        + source[layout + 16 : layout + 28]
    )
    start = pointer(source, 0x9B5EC)
    table = add(source[start : start + 1833 * 4] + address(new_layout))
    for pos in (0x9B5EC, 0x1A546C, 0x1A6694, 0x1A6D70, 0x1A8190):
        ref(pos, start, table)
    events = add(bytes(20))
    link = links([(4, 0, 0, 29), (1, 0, 0, 30)])
    header = add(
        address(new_layout)
        + address(events)
        + source[ocean + 8 : ocean + 12]
        + address(link)
        + source[river + 16 : river + 18]
        + pack("<H", 1834)
        + source[river + 20 : river + 28]
    )
    bank = 0x1516C90 + 96 * 4
    former = pointer(source, bank)
    ref(bank, former, add(source[former : former + 7 * 4] + address(header)))
    for name, side, offset in [(29, 3, 0), (30, 2, 0)]:
        head = map_header(source, name)
        ref(
            head + 12,
            pointer(source, head + 12),
            links(c.layout(0, name)[3] + [(side, offset, 96, 7)]),
        )
    for num, x, y, old, new in [
        (29, 0, 17, 0x15F9, 0x1170),
        (29, 0, 18, 0x15F9, 0x1170),
        (30, 0, 0, 0x1145, 0x1123),
    ]:
        width, _, data, _ = c.layout(0, num)
        setat(data + 2 * (width * y + x), pack("<H", old), pack("<H", new))
    # Native water and rod encounters inherit Route 114 through the same
    # owner dispatch used by Moon-Dream. Preserve existing six and beach.
    key = 0x6007
    owners = pointer(source, 0x89F928)
    ref(0x89F928, owners, add(source[owners : owners + 14] + pack("<H", 30)))
    setat(0x89F92C, pack("<I", 7), pack("<I", 8))
    at, limit = 0x1505010, 0x1505010 + 7328
    grid = [marker(x, y) for y in range(h) for x in range(w)]
    start = add(pack("<%dH" % len(grid), *grid))
    base = pointer(source, 0x17B184)
    original = pointer(source, 0x17B180)
    new = add(source[original:base] + pack("<IHHHxx", (start - base) // 2, key, w, h))
    assert base - original == 149 * 12
    ref(0x17B180, original, new)
    ref(0x17B178, original + 4, new + 4)
    setat(0x17B07C, pack("<H", 0x2995), pack("<H", 0x2996))
    hook = compile_hook(terrain)
    assert 0 < len(hook) <= 0x200
    setat(0x4F3900, bytes(len(hook)), hook)
    setat(0x151292, call(0x4F3700), call(0x4F3900))
    # Follow the actual western connection at row 31. Its repeating reef is
    # also what the 115 camera shows in the undefined northwest corner.
    assert (3, 31, 92, 69) in c.layout(0, 30)[3]
    west = pointer(source, map_header(source, 0x5C45))
    border = pointer(source, west + 8)
    assert source[border : border + 8] == pack("<H", 0x15F9) * 4
    assert source[west + 16 : west + 20] == source[layout + 16 : layout + 20]
    corner = compile_corner(new_layout, border)
    assert 0 < len(corner) <= 0x100
    setat(0x4F3B00, bytes(len(corner)), corner)
    setat(0x151786, bytes.fromhex("e31f0393"), call(0x4F3B00, 0x151786))
    if sha256(buf).hexdigest() != PILOT[edition]:
        raise ValueError("Unexpected binary. Check ARM GCC 14.2.1 and the source files.")
    return bytes(buf)


def build(dest):
    dest = dest.resolve()
    if dest.is_relative_to(ROOT):
        raise ValueError("Use um diretório privado novo fora do repositório")
    if dest.exists():
        raise FileExistsError(dest)
    manifest = json.loads((ROOT / "mods/hoenn/gen1-4-recuo/manifest.json").read_text())
    with TemporaryDirectory(dir=dest.parent) as tmp:
        copies = Path(tmp) / "roms"
        copies.mkdir()
        for ed in PARENT:
            name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
            old = (ROOT / "roms" / name).read_bytes()
            if PARENT[ed] != manifest[ed]["rom_sha256"]:
                raise ValueError("Recuo de Cinnabar")
            data = patch(old, ed)
            print(ed, sha256(data).hexdigest(), {k: len(v) for k, v in routes(Coast(data)).items()})
            (copies / name).write_bytes(data)
        copies.rename(dest)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
