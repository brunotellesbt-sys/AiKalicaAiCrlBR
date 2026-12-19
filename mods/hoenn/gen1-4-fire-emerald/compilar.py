"""Empacotar o fundo para a BIOS do GBA e compilar o título Thumb."""

from pathlib import Path
import sys, struct, subprocess
from tempfile import TemporaryDirectory
from PIL import Image
from montar import TITLE, HERE


def lz77(data):
    # SWI 12h escreve em pares. A distância mínima é de dois bytes.
    result = bytearray(struct.pack("<I", len(data) << 8 | 16))
    at = 0
    while at < len(data):
        flag = len(result)
        result.append(0)
        for bit in range(7, -1, -1):
            if at >= len(data):
                break
            size = 2
            for n in range(3, min(18, len(data) - at) + 1):
                index = data.rfind(data[at : at + n], max(0, at - 4096), at + n - 2)
                if index < 0:
                    break
                size = n
                distance = at - index
            if size == 2:
                result.append(data[at])
                at += 1
            else:
                result[flag] |= 1 << bit
                result.extend(struct.pack(">H", ((size - 3) << 12) | (distance - 1)))
                at += size
    return bytes(result) + bytes(-len(result) % 4)


def build(rom):
    sky = Image.open(HERE / "ceu.png")
    assert sky.mode == "P" and sky.size == (240, 160) and max(sky.tobytes()) < 144
    rgb = sky.getpalette()
    colors = [
        sum((channel >> 3) << (5 * k) for k, channel in enumerate(rgb[i : i + 3]))
        for i in range(0, len(rgb), 3)
    ]
    colors = (colors + [0] * 256)[:256]
    # Reservar 64 cores para o logotipo que o motor coloca em BG2.
    logo = struct.unpack_from("<224H", rom, 0x76C8F4)

    def dist(x, y):
        return sum((((x >> shift) & 31) - ((y >> shift) & 31)) ** 2 for shift in (0, 5, 10))

    table = [0]
    while len(table) < 64:
        table.append(max(logo, key=lambda x: min(dist(x, y) for y in table)))
    colors[144:208] = table
    lut = bytes(144 + min(range(64), key=lambda i: dist(x, table[i])) for x in logo)
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        def arm(tool, *args):
            subprocess.run(["arm-none-eabi-" + tool, *args], cwd=tmp, check=True)

        (tmp / "fundo.bin").write_bytes(lz77(sky.tobytes()))
        (tmp / "pal.bin").write_bytes(struct.pack("<256H", *colors))
        (tmp / "logo.bin").write_bytes(lut.ljust(256, b"\0"))
        (tmp / "gfx.s").write_text("""
.section .rodata
.align 2
.global palette, logoMap, sky
palette: .incbin "pal.bin"
logoMap: .incbin "logo.bin"
sky: .incbin "fundo.bin"
""")
        (tmp / "link.ld").write_text(
            "ENTRY(enter)\nSECTIONS { . = "
            + hex(0x8000000 + TITLE)
            + "; .text : { *(.entry) *(.text*) *(.rodata*) } }"
        )
        arm(
            "gcc",
            "-Os",
            "-Wall",
            "-Wextra",
            "-mthumb",
            "-mcpu=arm7tdmi",
            "-ffreestanding",
            "-S",
            HERE / "titulo.c",
            "-o",
            "titulo.s",
        )
        for name in ("titulo", "gfx"):
            arm("as", name + ".s", "-o", name + ".o")
        arm("ld", "-T", "link.ld", "titulo.o", "gfx.o", "-o", "titulo.elf")
        arm("objcopy", "-O", "binary", "-j", ".text", "titulo.elf", "titulo.bin")
        return (tmp / "titulo.bin").read_bytes()


if __name__ == "__main__":
    (HERE / "titulo.bin").write_bytes(build(Path(sys.argv[1]).read_bytes()))
