"""Build the Moon-Dream and Gratitude interiors on the Gen 1-4 campaign from #183."""

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
# The emulator driver also imports a different module named build.
spec = importlib.util.spec_from_file_location("chamber_patch", HERE / "build.py")
patch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patch)

HALL = (83, 5)
CRESSELIA = (97, 15)
DARKRAI = (97, 16)
SHAYMIN = (98, 44)
# Four private 512-byte palette tables. The shared tilesets also serve other caves.
PALETTES = {
    SHAYMIN: 0x1FEFC00,
    HALL: 0x1FEFE00,
    CRESSELIA: 0x1FF1500,
    DARKRAI: 0x1FF8D00,
}
# The gap following Jirachi’s bank holds 50 and 27 metatiles, respectively.
DEFINITIONS = {SHAYMIN: 0x1FD7B30, HALL: 0x1FD7E50}
ATTRIBUTES = {SHAYMIN: 0x1FF1700, HALL: 0x1FF1770}
BORDERS = {SHAYMIN: 0x1FF17B0, HALL: 0x1FF17B8}
COLORS = {
    CRESSELIA: {6: "fffbe7 e3f5f4 b4dceb 87bacf 6491b9 506697 373d72"},
    DARKRAI: {
        6: "e1dbe0 c4b9cf a490b3 836990 684d73 483554 291d3e",
        10: "baa5c8 9d86ad 79658d 50476e 353255 23203f 13152d",
    },
    HALL: {
        7: "f4ffec cbfbfb b1e8ee 8bcbdc 65a0c4 416596 293957",
        8: "c595b0 a8789c 88557c 6e426d 4a3359 372144 251633",
        9: "f5f6ff d9e2f8 b2c4e9 899acc 667bad 47588a 293963",
        10: "fff0cf d5c5e3 b29bc2 917baa 695780 493c63 2b254a",
        11: "d3d4ed acb6dd 8e9bc6 7783ad 565e90 383f68 232746",
    },
    SHAYMIN: {
        6: "fffbca ebf096 c7dd80 a2ca70 78ac64 4f8456 376148",
        8: "eafac2 c8e7ad a6cf96 86b884 97ece8 70dcda 54c6c6 45aaaf 318e9a 2b7384 f9fdde fcfbd2",
        10: "fff4bc e2e589 c0d475 94be60 65a060 447e52 2a5848",
    },
}


def install(rom, address, blob, limit):
    end = address + len(blob)
    if end > limit or rom[address:end] != b"\xff" * len(blob):
        raise ValueError(f"Occupied or insufficient space at {address:#x}")
    rom[address:end] = blob


def flowerbeds():
    # Two beds frame the entrance clearing. The outer edge of the winding
    # path leads to a second patch of flowers by the pool.
    beds = {
        2: (10, 11, 12),
        3: (10, 12),
        5: (13, 14, 15),
        6: (14, 15),
        7: (10, 15),
        8: (10, 11, 14),
        11: (15, 16),
        12: (13, 14),
        14: (6, 7),
        16: (5,),
        19: (7,),
        22: (4, 5),
        23: (4,),
        25: (11, 12),
        26: (8, 9),
        27: (15, 16, 18, 19),
    }
    return {(x, y): 7 if (x + y) % 3 else 9 for y, xs in beds.items() for x in xs}


def trails():
    # A crescent around the dark disc separates the two paths. The upper
    # left ladder leads to Cresselia, the lower right one to Darkrai.
    pattern = (
        ".+++..........",
        "..+++.........",
        "....++........",
        "....+++++.....",
        "...+++----....",
        "..+++------...",
        "..+++------...",
        "..+++------...",
        "...+++----....",
        "....+++++--...",
        "..........--..",
        "...........--.",
        "............-.",
    )
    return {
        (4 + x, 4 + y): 7 if symbol == "+" else 8
        for y, line in enumerate(pattern)
        for x, symbol in enumerate(line)
        if symbol != "."
    }


def private_floor(rom, room, layout, bank):
    width, height = struct.unpack_from("<II", rom, layout)
    offset = patch.ptr(rom, layout + 12)
    fmt = f"<{width * height}H"
    blocks = list(struct.unpack_from(fmt, rom, offset))
    border = struct.unpack_from("<4H", rom, patch.ptr(rom, layout + 8))
    graphics, attrs = patch.ptr(bank, 12), patch.ptr(bank, 16)
    marks = flowerbeds() if room == SHAYMIN else trails()
    definitions = bytearray()
    behaviors = bytearray()
    indices = {}

    def remap(block, palette=None):
        tile = block & 1023
        if tile < 512:
            assert palette is None
            return block
        index = tile - 512
        definition = struct.unpack_from("<8H", rom, graphics + 16 * index)
        behavior = struct.unpack_from("<H", rom, attrs + 2 * index)[0]
        if palette is not None:
            assert block in ((0x32F5, 0x3211) if room == SHAYMIN else (0x364,))
            if room == SHAYMIN:
                # Native foliage characters with alternate pink/cream petals.
                definition = (
                    tuple(palette << 12 | t for t in (16, 17, 32, 33)) + (0,) * 4
                )
            else:
                definition = tuple(palette << 12 | (v & 0xFFF) for v in definition)
        key = (definition, behavior)
        if key not in indices:
            indices[key] = 512 + len(indices)
            definitions.extend(struct.pack("<8H", *definition))
            behaviors.extend(struct.pack("<H", behavior))
        return (block & ~1023) | indices[key]

    floor = [
        remap(block, marks.get((i % width, i // width)))
        for i, block in enumerate(blocks)
    ]
    edge = struct.pack("<4H", *(remap(block) for block in border))
    end = DEFINITIONS[HALL] if room == SHAYMIN else 0x1FD8000
    install(rom, DEFINITIONS[room], definitions, end)
    install(rom, ATTRIBUTES[room], behaviors, BORDERS[SHAYMIN])
    install(rom, BORDERS[room], edge, BORDERS[room] + 8)
    patch.put_ptr(bank, 12, DEFINITIONS[room])
    patch.put_ptr(bank, 16, ATTRIBUTES[room])
    patch.put_ptr(rom, layout + 8, BORDERS[room])
    struct.pack_into(fmt, rom, offset, *floor)


def install_continue(rom):
    # Keep the #178 rival save migration intact. Redirect the layout initializer
    # inside InitMapFromSavedGame, before it reads cached block numbers.
    call = 0x151292
    target = 0x4E9F80
    if rom[call : call + 4] != bytes.fromhex("fff7c9fd"):
        raise ValueError("Unexpected saved-map loader")
    with tempfile.TemporaryDirectory() as td:
        obj = Path(td) / "continue.o"
        binary = obj.with_suffix(".bin")
        subprocess.run(
            ["arm-none-eabi-as", "-o", obj, HERE / "interiores-continue.s"], check=True
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary],
            check=True,
        )
        code = binary.read_bytes()
    if target + len(code) > 0x4EA000 or any(rom[target : target + len(code)]):
        raise ValueError("Occupied space before Good Rod")
    rom[target : target + len(code)] = code
    delta = target - (call + 4)
    assert 0 <= delta < 0x400000 and delta % 2 == 0
    struct.pack_into(
        "<HH", rom, call, 0xF000 | (delta >> 12), 0xF800 | ((delta >> 1) & 0x7FF)
    )


def build(data, edition):
    manifest = HERE.parent / "gen1-4-rival-team-fix/validation.json"
    expected = json.loads(manifest.read_text())[edition]["campanha"]["output_sha256"]
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Expected the #183 campaign in {edition}")
    rom = bytearray(data)
    for i, (room, palette) in enumerate(PALETTES.items()):
        map_header = patch.header(data, *room)
        layout = patch.ptr(data, map_header)
        assert data[layout + 24 : layout + 27] == bytes(3)
        secondary = patch.ptr(data, layout + 20)
        bank = bytearray(data[secondary : secondary + 24])
        source = patch.ptr(bank, 8)
        colors = bytearray(data[source : source + 512])
        for slot, ramp in COLORS[room].items():
            for j, color in enumerate(ramp.split(), start=1):
                struct.pack_into("<H", colors, slot * 32 + 2 * j, patch.rgb555(color))
        if room == SHAYMIN:
            assert data[map_header + 22] == 6
            rom[map_header + 22] = 0
            for slot, petals in ((7, "f989aa"), (9, "fff5c8")):
                for index, color in (
                    (4, "538653"),
                    (12, "fff8be"),
                    (13, "99c965"),
                    (15, petals),
                ):
                    struct.pack_into(
                        "<H", colors, 32 * slot + 2 * index, patch.rgb555(color)
                    )
        if room in DEFINITIONS:
            private_floor(rom, room, layout, bank)
        install(rom, palette, colors, palette + 512)
        patch.put_ptr(bank, 8, palette)
        address = 0x1FF8F00 + i * 24
        install(rom, address, bank, 0x1FF9000)
        patch.put_ptr(rom, layout + 20, address)
    install_continue(rom)
    return bytes(rom)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("campaign", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    result = build(args.campaign.read_bytes(), args.edition)
    args.out.write_bytes(result)
    print(sha256(result).hexdigest())
