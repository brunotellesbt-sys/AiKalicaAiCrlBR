"""Apply the edition's BPS or rebuild its 3 tilesets and Thumb renderer from source."""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source"
sys.path.insert(0, str(HERE.parents[2] / "tools/unova"))
from bps import apply

BASE = 0x08000000
START = 0x1FD8000
COAST03, COAST21 = 0x14D63D8, 0x14D73C4
SEA461, SEA474 = 0x14D7320, 0x14D97B0


def pointer(rom, offset):
    return struct.unpack_from("<I", rom, offset)[0] - BASE


def unpack_tiles(rom, offset):
    """BASE_ONLY Smol stream: halfword symbols followed by length/distance pairs."""
    sizes, encoded = struct.unpack_from("<II", rom, offset)
    if sizes & 15 != 1:
        raise ValueError("Expected a BASE_ONLY secondary tileset")
    words = sizes >> 18
    symbols = iter(struct.unpack_from(f"<{words}H", rom, offset + 8))
    pos = offset + 8 + 2 * words
    commands = iter(rom[pos:pos + (encoded >> 19)])
    tiles = []

    def length(low):
        return (low & 127) + (next(commands) << 7) if low & 128 else low

    for first in commands:
        count, distance = length(first), length(next(commands))
        if count:
            tiles.append(next(symbols))
            for _ in range(count):
                tiles.append(tiles[-distance])
        else:
            tiles.extend(next(symbols) for _ in range(distance))
    if len(tiles) * 2 != ((sizes >> 4) & 0x3fff) * 4 or next(symbols, None) is not None:
        raise ValueError("Incomplete tileset")
    return bytearray(struct.pack(f"<{len(tiles)}H", *tiles))


def rebuild(parent, data_delta=0, private_delta=0):
    # Re-linked base ROMs can move the original map and tileset data together.
    result = bytearray(parent)
    cursor = START + private_delta

    def append(data):
        nonlocal cursor
        address = (cursor + 3) & ~3
        cursor = address + len(data)
        if parent[address:cursor] != b"\xff" * len(data):
            raise ValueError(f"Occupied ROM at {address:#x}")
        result[address:cursor] = data
        return BASE + address

    def graft(host, donor, art, bank_start, slots, palette, colors):
        secondary = pointer(parent, host + 20)
        graphics = unpack_tiles(parent, pointer(parent, secondary + 4))
        pal_addr = pointer(parent, secondary + 8)
        palettes = bytearray(parent[pal_addr:pal_addr + 512])
        donor_primary = pointer(parent, donor + 16)
        donor_palette = pointer(parent, donor_primary + 8) + 4 * 32
        pixels = (SOURCE / (art + ".4bpp")).read_bytes()
        used = sorted({n for b in pixels for n in (b >> 4, b & 15)} - {0})
        remap = dict(zip(used, colors, strict=True))
        remap[0] = 0
        for index in used:
            src = donor_palette + 2 * index
            dest = 32 * palette + 2 * remap[index]
            palettes[dest:dest + 2] = parent[src:src + 2]
        for tile, slot in enumerate(slots):
            start = (slot - bank_start) * 32
            if graphics[start:start + 32] != bytes(32):
                raise ValueError("Expected an empty tile")
            graphics[start:start + 32] = bytes(
                remap[b & 15] | (remap[b >> 4] << 4) for b in pixels[tile * 32:(tile + 1) * 32]
            )
        header = bytearray(parent[secondary:secondary + 24])
        header[0] = 0  # The grafted tiles are stored uncompressed.
        struct.pack_into("<II", header, 4, append(graphics), append(palettes))
        bank = append(header)
        water = (0x41c6, 0x41c7, 0x41c7, 0x41c6)
        append(struct.pack("<8H", *water, *(palette << 12 | s for s in slots)))
        struct.pack_into("<I", result, host + 20, bank)
        return bank

    coast03, coast21 = COAST03 + data_delta, COAST21 + data_delta
    sea461, sea474 = SEA461 + data_delta, SEA474 + data_delta
    last_four = (1020, 1021, 1022, 1023)
    graft(coast03, sea461, "frlg", 512, last_four, 6, (1, 5, 6, 8, 9))
    shared = graft(sea461, coast03, "hoenn", 640, last_four, 10, (4, 5, 6, 8, 9, 13))
    graft(coast21, sea474, "frlg", 512, (988, 989, 995, 996), 6, (1, 2, 5, 6, 13))
    struct.pack_into("<I", result, sea474 + 20, shared)

    entry = append(b"")
    with tempfile.TemporaryDirectory() as scratch:
        elf = Path(scratch) / "render.elf"
        binary = elf.with_suffix(".bin")
        subprocess.run([
            "arm-none-eabi-gcc", "-mthumb", "-mcpu=arm7tdmi", f"-DCOASTAL_DATA_DELTA={data_delta}",
            f"-DCOASTAL_PRIVATE_DELTA={private_delta}", "-Os", "-ffreestanding",
            "-fno-builtin", "-fno-unwind-tables", "-ffunction-sections", "-fdata-sections",
            "-nostdlib", "-Wl,--build-id=none", f"-Wl,-Ttext={entry:#x}", "-Wl,-e,render",
            SOURCE / "render.c", SOURCE / "native.S", "-o", elf,
        ], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "-j", ".rodata",
                        elf, binary], check=True)
        append(binary.read_bytes())
    # Preserve r0 while loading the Thumb target into r12.
    hook = bytes.fromhex("01b40248844601bc6047c046") + struct.pack("<I", entry | 1)
    result[0x135a44:0x135a44 + len(hook)] = hook
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rebuild", action="store_true", help="compile source with the ARM GCC toolchain")
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    editions = json.loads((HERE / "validation.json").read_text())["editions"]
    parent_hash = digest(parent)
    record = next((e for e in editions.values() if e["parent_sha256"] == parent_hash), None)
    if record is None:
        parser.error("A ROM de entrada deve ser Gen 1–4 Normal ou Hard com dex-habitat-hints")
    if args.rebuild:
        target = rebuild(parent)
    else:
        patch = (HERE / record["patch"]).read_bytes()
        if digest(patch) != record["patch_sha256"]:
            parser.error("SHA-256 do patch incorreto")
        target = apply(patch, parent)
    if digest(target) != record["rom_sha256"]:
        parser.error("A saída diverge da candidata testada no emulador")
    with args.output.open("xb") as dest:
        dest.write(target)
    print(record["rom_sha256"], args.output)


if __name__ == "__main__":
    main()
