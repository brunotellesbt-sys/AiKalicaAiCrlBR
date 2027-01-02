"""Compor o piso da mansão antes de sobrepor as folhas e a cabeceira."""
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from

HERE = Path(__file__).resolve().parent
BLOCKS = 0x1545D60
ATTR = BLOCKS + 9 * 16


def install_floor(data, game):
    from mapa import pointer, unpack_tiles

    layout = game.layouts[771]
    primary = pointer(data, layout + 16)
    private = pointer(data, layout + 20)
    assert (primary, private) == (0x15455B0, 0x15455C8)
    pal = pointer(data, primary + 8)
    tiles = unpack_tiles(data, pointer(data, primary + 4))
    bed = pointer(data, private + 4)
    gfx = bytearray(unpack_tiles(data, bed))
    old = pointer(data, private + 12)
    blocks = bytearray(data[old:old + 96])
    attrs = data[old + 96:old + 120]
    colors = [0]  # paleta 3 livre nos quatro andares
    mixed = {}

    def block(n):
        return unpack_from("<8H", data, pointer(data, primary + 12) + 16 * n)

    def pixel(word, i):
        i ^= (7 if word & 1024 else 0) | (56 if word & 2048 else 0)
        return (tiles[(word & 1023) * 32 + i // 2] >> (4 * (i % 2))) & 15

    def merge(bg, fg):
        if not fg:
            return bg
        # Alguns pixels da borda são transparentes e mostram o parquê.
        # Resolver o espelhamento e guardar a cor original de cada pixel.
        pixels = []
        for i in range(64):
            word = fg if pixel(fg, i) else bg
            index = (word >> 12) * 16 + pixel(word, i)
            color = unpack_from("<H", data, pal + 2 * index)[0]
            if color not in colors:
                colors.append(color)
            pixels.append(colors.index(color))
        tile = bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))
        if tile not in mixed:
            mixed[tile] = 0x3280 + len(gfx) // 32
            gfx.extend(tile)
        return mixed[tile]

    def carpet(n):
        w = block(n)
        return [merge(a, b) for a, b in zip(w[:4], w[4:])]

    for side in range(2):
        pack_into("<4H", blocks, side * 16, *carpet(0x44))
    for n in (0x5C, 0x5B, 0x5E):
        blocks.extend(pack("<8H", *carpet(n), *block(0x47)[4:]))
    plant = pointer(data, primary + 16) + 4 * 0x47
    attrs += data[plant:plant + 4] * 3
    compress = run_path(str(HERE.parent / "gen1-4-fosseis-hisui/icones.py"))["lz77"]
    packed = compress(bytes(gfx))
    if len(colors) > 16 or bed + len(packed) > old or any(data[BLOCKS:ATTR+len(attrs)]):
        raise ValueError(("Banco privado da mansão", len(colors), len(packed)))
    data[bed:old] = packed.ljust(old - bed, b"\0")
    assert unpack_tiles(data, bed) == gfx
    pack_into(f"<{len(colors)}H", data, pal + 3 * 32, *colors)
    pack_into("<II", data, private + 12, 0x08000000 + BLOCKS, 0x08000000 + ATTR)
    data[BLOCKS:ATTR] = blocks
    data[ATTR:ATTR+len(attrs)] = attrs
