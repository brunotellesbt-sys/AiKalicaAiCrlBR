"""Registra 96.6 nos índices da campanha, em uma cópia descartável da campanha após #228."""
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = ROOT / "mods/hoenn/gen1-4-golpes-manuais/manifest.json"
OLD = HERE.parent / "integracao-ia1-pos-221"
sys.path[:0] = [str(OLD), str(ROOT / "tools/hoenn")]
from migracao import BEACH, candidate
from atlas_surf_runtime import _chunks, _tables
from prepare_lunar_beach import ORIGIN, WIDTH, HEIGHT
from cavernas import patch

CHUNK = struct.Struct("<HhhBB")
MOON = BEACH[0] * 256 + BEACH[1]
SCRATCH = 0x4DC000
END = 0x4E5000
BASE = 0x08000000


def tables(raw):
    plan = dict(scale=8, chunks=[
        dict(group=m >> 8, number=m & 255, origin=(x, y), width=w, height=h)
        for m, x, y, w, h in CHUNK.iter_unpack(raw)
    ])
    info = _tables(_chunks(plan))
    assert info["group_base"] == 90 and info["row_base"] + len(info["row_ranges"]) == 29
    assert (len(raw) // 8, info["row_base"]) in ((532, 9), (533, 7))
    return {
        "groups": b"".join(struct.pack("<HH", *v) for v in info["group_ranges"]),
        "rows": b"".join(struct.pack("<HHHxx", *v) for v in info["row_ranges"]),
        "slots": struct.pack(f'<{len(info["slots"])}H', *info["slots"]),
        "refs": struct.pack(f'<{len(info["row_chunks"])}H', *info["row_chunks"]),
    }


def register(rom):
    # Read-only table copies in the field engine, map menu and Dive code.
    pos = SCRATCH
    assert not any(rom[pos:END])

    def store(data):
        nonlocal pos
        addr = pos
        pos = (pos + len(data) + 3) & ~3
        assert pos <= END
        rom[addr:addr + len(data)] = data
        return addr

    def redirect(site, old, new):
        assert patch.ptr(rom, site) == old
        patch.put_ptr(rom, site, new)

    def replace(offset, old, new):
        assert len(old) == len(new) and rom[offset:offset + len(old)] == old
        rom[offset:offset + len(old)] = new

    original = bytes(rom[0x6F8E10:0x6F9EB0])
    expanded = original + CHUNK.pack(MOON, *ORIGIN, WIDTH, HEIGHT)
    old, new = tables(original), tables(expanded)
    for base in (0x6F6F90, 0x918844, 0xAA09E4):
        replace(base, old["groups"], new["groups"])
    indices = {
        "chunks": {0x6F8E10: (0x150060, 0x150144, 0x1501A0), 0x9ED8D4: (0x17B174,), 0xAA7DC4: (0x1A594C,)},
        "slots": {0x6F8954: (0x15005C,), 0x9ED418: (0x17B170,), 0xAA7908: (0x1A5948,)},
        "refs": {0x6F83AC: (0x150148,), 0xAA7360: (0x1A5964,)},
        "rows": {0x6F88B4: (0x150140,), 0xAA7868: (0x1A5960,)},
    }
    old["chunks"], new["chunks"] = original, expanded
    for key, previous in indices.items():
        offset = store(new[key])
        for start, sites in previous.items():
            assert rom[start:start + len(old[key])] == old[key], key
            for site in sites:
                redirect(site, start, offset)

    # The new beach extends the northern limit by two 32-tile bands.
    # Both the field lookup and the inlined Dive lookup use these bounds.
    for start, maximum in ((0x150084, 0x15008C), (0x1A57F6, 0x1A5800)):
        replace(start, bytes((9, 0x3B)), bytes((7, 0x3B)))
        replace(maximum, bytes((19, 0x2B)), bytes((21, 0x2B)))

    # JourneyAtlasHeaderChunk uses index = layoutId - 1121 and an upper
    # bound in groups of four. Pad the three unused entries with zero.
    assert struct.unpack_from("<i", rom, 0x150198)[0] == -1121
    slots = list(struct.unpack_from("<532H", rom, 0x6F7F84))
    assert slots == list(range(1, 533))
    for i, (m, *_) in enumerate(CHUNK.iter_unpack(expanded)):
        layout = struct.unpack_from("<H", rom, patch.header(rom, m >> 8, m & 255) + 18)[0]
        assert layout == (1121 + i if i < 532 else 1833)
    slots.extend([0] * (716 - len(slots)))
    slots[1833 - 1121] = 533
    redirect(0x15019C, 0x6F7F84, store(struct.pack("<716H", *slots)))
    replace(0x15015C, bytes((133, 34)), bytes((179, 34)))

    # Native binary search in MapGridGetMetatileIdAt. Preserve all existing
    # entries and the original renderer. Undefined water remains impassable.
    limits = bytes(rom[0x6F701C:0x6F7F84])
    ids = [i for i, _, _ in struct.iter_unpack("<HHHxx", limits)]
    assert len(ids) == 493 and ids == sorted(set(ids)) and ids[-1] == MOON - 1
    assert rom[0x135A50:0x135A54] == bytes.fromhex("79f5fe09")
    redirect(0x151F80, 0x6F701C, store(limits + struct.pack("<HHHxx", MOON, 299, 579)))
    for offset in (0x151E66, 0x151E8E):
        replace(offset, b"\xee", b"\xef")

    # Route12OuterSea (76.18). Zero means no alias, so the table stores owner+1.
    owners = bytes(rom[0x89F930:0x89F93C])
    redirect(0x89F928, 0x89F930, store(owners + struct.pack("<H", 0x4C13)))
    replace(0x89F92C, b"\x06\x00", b"\x07\x00")


def build(data, edition):
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    result = candidate(data, edition, register=register, manifest=MANIFEST)
    # Private data uses gaps in the old trainer bank. Every nonzero byte
    # stays intact except for the known Continue routine in cavernas.py.
    for offset in range(0x4DBC78, 0x4DBC78 + 3466 * 52):
        if data[offset] and not 0x4E9F80 <= offset < 0x4EA000:
            assert result[offset] == data[offset], hex(offset)
    return result


if __name__ == "__main__":
    # Pipe the test image to equipes.py without saving it to the working tree.
    if sys.stdout.isatty():
        raise SystemExit("Execute equipes.py --lunar")
    source, edition = sys.argv[1:]
    sys.stdout.buffer.write(build(Path(source).read_bytes(), edition))
