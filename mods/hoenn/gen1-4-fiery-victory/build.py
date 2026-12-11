"""Move Heatran to Fiery Path and Jirachi to Hoenn Victory Road on Gen 1–4."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
BASE = 0x08000000
POINT = struct.Struct("<HHBB2xI")
AREA = struct.Struct("<HHBBBB")
# The #174 cartridges already include the coast and Good Rod. Also accept the
# #170 Dewford counter and the #175 Four Island fix as additional parents.
PARENTS = {
    "Normal": (
        "a8f660574fa05a145c65157a80740099c9bb0cbd2df53ab30997587c0afc6426",
        "5213a49622a3ab2a7c7edf7a938cf0a1de4c0f00f613d0d4186fd1a4c7a8bd38",
        "07062559d8c0e6d0eda62f2df6fb5732488f265dd4e33d1a0a694d768f8b1a5a",
    ),
    "Hard": (
        "c43c700583a8bb2bc447acf096de0350612546ac8455657a67f3c2eae8e2c98c",
        "0ffc265f78c9fd8c4954dd48de2feb1f0d2622adc1aff0e03fcc414018f9a556",
        "2c9929c75b297222f06a3f738e292691f7c3490e36aa8833aee4b6076f303beb",
    ),
}
ROOMS = {
    "Jirachi": (385, 31, 14, 2, 0x4A, (48, 75)),
    "Heatran": (485, 33, 43, 5, 0x46, (138, 94)),
}
ALLOCATIONS = {"Jirachi": (0x1FD7700, 0x1FD8000), "Heatran": (0x1FEF800, 0x1FF0000)}


def ptr(data, offset):
    return struct.unpack_from("<I", data, offset)[0] - BASE


def put_ptr(data, offset, target):
    struct.pack_into("<I", data, offset, target + BASE)


def header(data, group, number):
    return ptr(data, ptr(data, 0x1516C90 + 4 * group) + 4 * number)


def entrance(data, group, number, index):
    events = ptr(data, header(data, group, number) + 4)
    assert index < data[events + 1]
    return ptr(data, events + 8) + 8 * index


def rgb555(color):
    red, green, blue = bytes.fromhex(color)
    return (red >> 3) | ((green >> 3) << 5) | ((blue >> 3) << 10)


def recolor(original, name):
    red, green, blue = original & 31, (original >> 5) & 31, (original >> 10) & 31
    light = (3 * red + 5 * green + 2 * blue) // 10
    if name == "Jirachi":
        r, g, b = (
            (red + light) // 3,
            (green + 2 * light) // 4,
            3 + (blue + 3 * light) // 4,
        )
    else:
        r, g, b = 3 + (red + 4 * light) // 4, (green + light) // 3, (blue + light) // 4
    return min(r, 31) | (min(g, 31) << 5) | (min(b, 31) << 10)


def decorate(rom, name):
    _, room, *_ = ROOMS[name]
    start, end = ALLOCATIONS[name]
    assert all(b == 255 for b in rom[start:end])
    cursor = start

    def store(block):
        nonlocal cursor
        address = (cursor + 3) & ~3
        cursor = address + len(block)
        if cursor > end:
            raise ValueError("Room assets exceed the tested allocation")
        rom[address:cursor] = block
        return address

    layout = ptr(rom, header(rom, 98, room))
    width, height = struct.unpack_from("<II", rom, layout)
    block_ptr = ptr(rom, layout + 12)
    border_ptr = ptr(rom, layout + 8)
    blocks = list(struct.unpack_from(f"<{width * height}H", rom, block_ptr))
    bw, bh = rom[layout + 25 : layout + 27]
    # Emerald layouts in this release use the engine's default 2x2 border.
    if bw == 0 and bh == 0:
        bw = bh = 2
    border = list(struct.unpack_from(f"<{bw * bh}H", rom, border_ptr))
    sec = ptr(rom, layout + 20)
    tile_defs, attrs = ptr(rom, sec + 12), ptr(rom, sec + 16)
    used = sorted({value & 1023 for value in blocks + border if value & 1023 >= 512})
    new_ids = {old: 512 + i for i, old in enumerate(used)}
    meta = bytearray()
    behaviors = bytearray()
    for mid in used:
        m = tile_defs + 16 * (mid - 512)
        meta.extend(rom[m : m + 16])
        a = attrs + 2 * (mid - 512)
        behaviors.extend(rom[a : a + 2])

    def remap(value):
        mid = value & 1023
        return (value & ~1023) | new_ids.get(mid, mid)

    blocks = [remap(v) for v in blocks]
    new_border = [remap(v) for v in border]
    put_ptr(rom, layout + 8, store(struct.pack(f"<{len(border)}H", *new_border)))
    # Keep native graphics, metatile behavior, elevation and collision. Only
    # these private layouts point at the new metatile and palette banks.
    colors = bytearray(rom[ptr(rom, sec + 8) : ptr(rom, sec + 8) + 512])
    for i in range(6 * 16, 13 * 16):
        color = struct.unpack_from("<H", colors, 2 * i)[0]
        struct.pack_into("<H", colors, 2 * i, recolor(color, name))

    def mark(x, y, definition):
        i = y * width + x
        assert blocks[i] & 0xC00 and len(definition) == 8
        local_id = (blocks[i] & 1023) - 512
        template = struct.unpack_from("<H", behaviors, 2 * local_id)[0]
        new_id = 512 + len(meta) // 16
        meta.extend(struct.pack("<8H", *definition))
        behaviors.extend(struct.pack("<H", template))
        blocks[i] = (blocks[i] & ~1023) | new_id

    if name == "Jirachi":
        # The opening uses existing rock tiles as its frame. The night sky is
        # built from native character tiles with four room-local color ramps.
        motif = json.loads((HERE / "motivos.json").read_text())
        solid = {8: 190, 5: 191, 2: 262, 12: 264, 14: 270, 9: 286, 3: 353, 4: 388}
        bottom = []
        top = []
        for part, bank_id in zip(motif["quadrants"], (6, 7, 8, 12), strict=True):
            palette = [rgb555(motif["colors"][int(c)]) for c in part["palette"]]
            struct.pack_into("<16H", colors, 32 * bank_id, *palette)
            opaque = next(
                tile for index, tile in solid.items() if palette[index] == palette[0]
            )
            bottom.append(bank_id << 12 | opaque)
            top.append(bank_id << 12 | part["tile"])
        # A single continuous view with one large light and smaller points.
        for x, pattern in enumerate(
            ((2, 3, 3, 2), (3, 2, 3, 3), (0, 1, 2, 3), (3, 3, 2, 3), (2, 3, 3, 2)),
            start=4,
        ):
            mark(x, 3, [bottom[i] for i in pattern] + [top[i] for i in pattern])
    else:
        # Illuminate crevices of the existing rock face, preserving both the
        # transparent shape of its upper layer and the collision attributes.
        ramp = (
            "251e2a",
            "785040",
            "834737",
            "964c36",
            "a65437",
            "e16434",
            "ffa846",
            "ffdb69",
        )
        for i, color in enumerate(ramp):
            struct.pack_into("<H", colors, 32 * 7 + 2 * i, rgb555(color))
        for x, y in ((4, 2), (5, 2), (7, 2), (8, 3), (8, 4)):
            local = (blocks[y * width + x] & 1023) - 512
            tiles = struct.unpack_from("<8H", meta, 16 * local)
            definition = [
                v if v >> 12 != 10 else (v & 0xFFF) | (7 << 12) for v in tiles
            ]
            mark(x, y, definition)
    struct.pack_into(f"<{len(blocks)}H", rom, block_ptr, *blocks)
    bank = bytearray(rom[sec : sec + 24])
    for offset, blob in ((8, colors), (12, meta), (16, behaviors)):
        put_ptr(bank, offset, store(blob))
    put_ptr(rom, layout + 20, store(bank))


def build(parent):
    digest = hashlib.sha256(parent).hexdigest()
    if not any(digest in pair for pair in PARENTS.values()):
        raise ValueError("Expected a tested Gen 1–4 #174 cartridge")
    rom = bytearray(parent)
    for name, other in [("Jirachi", "Heatran"), ("Heatran", "Jirachi")]:
        species, room, old_parent, old_door, old_section, old_xy = ROOMS[name]
        _, other_room, new_parent, new_door, new_section, new_xy = ROOMS[other]
        outward = entrance(rom, 24, old_parent, old_door)
        assert tuple(rom[outward + 5 : outward + 8]) == (0, room, 98)
        rom[outward + 6] = other_room
        inward = entrance(rom, 98, room, 0)
        assert tuple(rom[inward + 5 : inward + 8]) == (old_door, old_parent, 24)
        rom[inward + 5 : inward + 8] = bytes((new_door, new_parent, 24))
        room_header = header(rom, 98, room)
        assert rom[room_header + 20] == old_section
        rom[room_header + 20] = new_section
        mid = 98 * 256 + room
        markers = [
            i
            for i in range(0x90495C, 0x90495C + 0x4F58, AREA.size)
            if AREA.unpack_from(rom, i) == (species, mid, *old_xy, 1, 0)
        ]
        (marker,) = markers
        rom[marker + 4 : marker + 6] = bytes(new_xy)
        points = [
            i
            for i in range(0x9E6FE8, 0x9EA918, POINT.size)
            if POINT.unpack_from(rom, i)[:4] == (mid, old_section, *old_xy)
        ]
        (point,) = points
        struct.pack_into("<HBB", rom, point + 2, new_section, *new_xy)
        decorate(rom, name)
    return bytes(rom)


def from_public(parent):
    """Rebuild the #174 candidate, then carry over the #170 counter's verified edits."""
    root = HERE.parent
    manifest = json.loads(
        (root / "gen1-4-dewford-training/validation.json").read_text()
    )
    digest = hashlib.sha256(parent).hexdigest()
    edition = next(
        (
            edition
            for edition, record in manifest.items()
            if record["parent_sha256"] == digest
        ),
        None,
    )
    if edition is None:
        return parent
    sys.path.insert(0, str(HERE.parents[2] / "tools/unova"))
    from bps import apply

    coast_dir = root / "atlas-reef-seams"
    coast_meta = json.loads((coast_dir / "validation.json").read_text())["campaign"][
        edition
    ]
    coast = apply((coast_dir / coast_meta["patch"]).read_bytes(), parent)
    rival_dir = root / "gen1-4-third-rival"
    rival_meta = json.loads((rival_dir / "validation.json").read_text())["editions"][
        edition
    ]
    if hashlib.sha256(coast).hexdigest() != rival_meta["input_sha256"]:
        raise ValueError("Unexpected coast build")
    rival = bytearray(apply((rival_dir / rival_meta["patch"]).read_bytes(), coast))
    if hashlib.sha256(rival).hexdigest() != PARENTS[edition][0]:
        raise ValueError("Unexpected third rival build")
    shop = apply(
        (root / "gen1-4-dewford-training" / (edition + ".bps")).read_bytes(), parent
    )
    if hashlib.sha256(shop).hexdigest() != manifest[edition]["rom_sha256"] or len(
        shop
    ) != len(parent):
        raise ValueError("Unexpected Dewford build")
    for i, (before, after) in enumerate(zip(parent, shop)):
        if before != after:
            if rival[i] != before:
                raise ValueError(f"Dewford edit overlaps another layer at {i:#x}")
            rival[i] = after
    if hashlib.sha256(rival).hexdigest() != PARENTS[edition][1]:
        raise ValueError("Unexpected combined build")
    spec = importlib.util.spec_from_file_location(
        "four_island", root / "gen1-4-four-island/build.py"
    )
    repair = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(repair)
    fixed = repair.build(rival)
    if hashlib.sha256(fixed).hexdigest() != PARENTS[edition][2]:
        raise ValueError("Unexpected Four Island build")
    return fixed


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    result = build(from_public(a.parent.read_bytes()))
    with a.output.open("xb") as f:
        f.write(result)
    print(hashlib.sha256(result).hexdigest())
