"""Rebuild the eight private gym layouts from the cumulative pair."""

import argparse
import json
import struct
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-golpes-manuais"
sys.path[:0] = [str(HERE), str(HERE.parent / "gen1-4-fachadas")]
from fachadas import HOOK, STUB, apply, bps, call, header, pointer
from plantas import MATERIALS, SPECS, check, layout, leader

ENTRY = 0x4E7800
BANKS = {1: 0x4E4000, 3: 0x4E5000}
EDITIONS = ("Normal", "Hard")


def digest(data):
    return sha256(data).hexdigest()


def unpack(d, off):
    size = struct.unpack_from("<I", d, off)[0]
    assert size == 0x400010
    out = bytearray()
    off += 4
    while len(out) < size >> 8:
        flags = d[off]
        off += 1
        for shift in reversed(range(8)):
            if len(out) >= size >> 8:
                break
            if flags & (1 << shift):
                count = (d[off] >> 4) + 3
                dist = 1 + ((d[off] & 15) << 8) + d[off + 1]
                off += 2
                for _ in range(count):
                    out.append(out[-dist])
            else:
                out.append(d[off])
                off += 1
    assert len(out) == 16384
    return out


def pack(raw):
    # These banks have < 48 occupied characters. Encode literal graphics,
    # then repeat only the blank tail. Use distance two for GBA VRAM.
    assert len(raw) == 16384 and not any(raw[47 * 32 :])
    out = bytearray(struct.pack("<I", 0x400010))
    end = 48 * 32
    for i in range(0, end, 8):
        out.append(0)
        out.extend(raw[i : i + 8])
    left = 16384 - end
    while left:
        pos = len(out)
        out.append(0)
        for bit in reversed(range(8)):
            if left >= 3:
                n = min(left, 18)
                out[pos] |= 1 << bit
                out.extend(((n - 3) * 16, 1))
                left -= n
            elif left:
                out.append(0)
                left -= 1
    return out + bytes(-len(out) % 4)


def room(data, i):
    top = header(data, (87, i))
    events = pointer(data, top + 4)
    layout_at = pointer(data, top)
    assert struct.unpack_from("<II", data, layout_at) == SPECS[i][1:3]
    assert data[events : events + 2] == bytes([6, 2])
    return (
        pointer(data, layout_at + 12),
        pointer(data, events + 4),
        pointer(data, layout_at + 20),
    )


def nursery(rom, i, bank):
    # These top and bottom halves originally tiled an overlapping hedge.
    # Keep the native 16px trunk, round off the cut foliage, remove the
    # turquoise garden shadow and expose the gym's own walking floor.
    gfx = unpack(rom, pointer(rom, bank + 4))
    meta = pointer(rom, bank + 12)
    base = 6 if i == 1 else 4
    floor = MATERIALS[i][2]
    blossom = 10 if i == 1 else 9

    def words(idx):
        return list(struct.unpack_from("<8H", rom, meta + 16 * idx))

    low = words(base + 2)
    high = words(base)
    assert high[4:6] == low[4:6] and low[6:] == words(base + 3)[6:]
    colors = high[4] & 0xF000
    crown = [
        "0000000000000000",
        "0000000000000000",
        "0000000000000000",
        "0000001111000000",
        "0000013553100000",
        "0000135665310000",
        "0001356776531000",
        "0003567777653000",
        "00c5667777665c00",
        "00c5566776655c00",
    ]
    for y, s in enumerate(crown):
        for x in range(0, 16, 2):
            offset = (40 + 2 * (y // 8) + x // 8) * 32 + 4 * (y % 8) + (x % 8) // 2
            gfx[offset] = int(s[x + 1] + s[x], 16)
    for j in range(2):
        src = (high[6 + j] & 511) * 32
        gfx[32 * (42 + j) + 8 : 32 * (43 + j)] = gfx[src + 8 : src + 32]
        offset = (low[6 + j] & 511) * 32
        for k in range(offset, offset + 32):
            v = gfx[k]
            gfx[k] = (0 if v >> 4 == 4 else v & 240) | (0 if v & 15 == 4 else v & 15)
    for idx in (*range(base, base + 4), blossom):
        overlay = words(idx)[4:]
        if idx in (base, base + 1):
            overlay = [colors + 512 + k for k in range(40, 44)]
        struct.pack_into("<8H", rom, meta + idx * 16, *(words(floor)[:4] + overlay))
    encoded = pack(gfx)
    addr = BANKS[i]
    assert len(encoded) <= 4096 and not any(rom[addr : addr + 4096])
    rom[addr : addr + len(encoded)] = encoded
    struct.pack_into("<I", rom, bank + 4, addr + 0x08000000)
    assert unpack(rom, addr) == gfx


def install_room(rom, i):
    _name, w, h, _path, _ = SPECS[i]
    c = w // 2
    grid, actors, bank = room(rom, i)
    assert rom.count(struct.pack("<I", bank + 0x08000000)) == 1
    if i in BANKS:
        nursery(rom, i, bank)
    if i == 6:
        # The donor base starts a second column. Close both ends on this floor.
        meta = pointer(rom, bank + 12)
        floor = struct.unpack_from("<4H", rom, meta + 4 * 16)
        top = struct.unpack_from("<4H", rom, meta + 6 * 16 + 8)
        bottom = [t ^ 0x800 for t in top[2:] + top[:2]]
        struct.pack_into("<8H", rom, meta + 6 * 16, *floor, *top)
        struct.pack_into("<8H", rom, meta + 8 * 16, *floor, *bottom)
    cells, trail, props, students = layout(i)
    check(i, cells - set(props), students)
    floor_at = pointer(rom, bank + 16)
    cap, body, plain, route = MATERIALS[i]
    for tile in (plain, route):
        assert not rom[floor_at + tile * 2]
    for y in range(3, h - 1):
        for x in range(1, w - 1):
            p = x, y
            if p in props:
                word = 0x3600 + props[p]
            elif p in cells:
                word = 0x3200 + (route if p in trail else plain)
            else:
                exposed = any((x, y + t) in cells for t in (-1, 1))
                word = 0x3600 + (cap if exposed else body)
            struct.pack_into("<H", rom, grid + (w * y + x) * 2, word)
    assert struct.unpack_from("<hh", rom, actors + 4) == leader(i)
    assert struct.unpack_from("<hh", rom, actors + 28) == (c + 3, h - 3)
    struct.pack_into("<h", rom, actors + 28, c + 4)
    for j, (x, y, facing) in enumerate(students):
        event = actors + (2 + j) * 24
        assert rom[event] == 3 + j and rom[event + 12] == 1 and rom[event + 14] == 6
        struct.pack_into("<hh", rom, event + 4, x, y)
        rom[event + 9] = facing
    return struct.pack("<IBBBB", actors + 0x08000000, c + 4, c, h - 3, 0)


def assemble():
    with TemporaryDirectory() as folder:
        obj = Path(folder) / "resume.o"
        target = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", "-o", obj, HERE / "plantas.s"], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", obj, target],
            check=True,
        )
        return target.read_bytes()


def transform(source):
    if not __debug__:
        raise RuntimeError("Do not disable room checks")
    rom = bytearray(source)
    code = bytes.fromhex((HERE / "continue.hex").read_text())
    table = b"".join(install_room(rom, i) for i in range(8))
    if (
        len(code) + len(table) > 512
        or any(rom[ENTRY : ENTRY + 512])
        or rom[HOOK : HOOK + 4] != call(STUB)
    ):
        raise ValueError("Unexpected Continue chain or occupied space")
    rom[ENTRY : ENTRY + len(code) + len(table)] = code + table
    rom[HOOK : HOOK + 4] = call(ENTRY)
    return bytes(rom)


def install(source, ed):
    rec = json.loads((HERE / "manifest.json").read_text())[ed]
    parent = json.loads((BASE / "manifest.json").read_text())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if (
        not digest(source) == rec["parent_sha256"] == parent["rom_sha256"]
        or digest(patch) != rec["bps_sha256"]
    ):
        raise ValueError("Wrong base or invalid gym patch")
    data = apply(patch, source)
    if digest(data) != rec["rom_sha256"] or data != transform(source):
        raise ValueError("Unexpected gym layout")
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    assert a.base.resolve() != a.out.resolve()
    assert assemble() == bytes.fromhex((HERE / "continue.hex").read_text())
    a.out.mkdir(parents=True, exist_ok=True)
    results = {}
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        data = (a.base / name).read_bytes()
        assert (
            digest(data)
            == json.loads((BASE / "manifest.json").read_text())[ed]["rom_sha256"]
        )
        new = transform(data)
        patch = bps(data, new)
        assert apply(patch, data) == new and len(data) == len(new)
        (a.out / name).write_bytes(new)
        (a.out / f"{ed}.bps").write_bytes(patch)
        results[ed] = {
            "parent_sha256": digest(data),
            "rom_sha256": digest(new),
            "bps_sha256": digest(patch),
        }
        print(ed, digest(new), len(patch))
    (a.out / "manifest.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
