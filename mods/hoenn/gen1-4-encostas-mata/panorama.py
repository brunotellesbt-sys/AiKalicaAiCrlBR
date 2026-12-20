"""Ler a mesma janela de 35 × 11 blocos da referência com a paleta diurna."""

from functools import cache
from struct import iter_unpack, unpack_from

from PIL import Image


def panorama(game):
    # Campaign separa a arte em duas páginas de 512 blocos.
    banks = [game.resources[game.banks[1837, i].split("_")[1]] for i in (0, 1)]
    colors = [
        tuple(((rgb >> shift) & 31) * 8 for shift in (0, 5, 10))
        for i in range(13)
        for (rgb,) in iter_unpack("<H", banks[int(i >= 6)][3][i])
    ]

    @cache
    def paint(block):
        tile = Image.new("RGB", (16, 16))
        pieces = unpack_from("<8H", banks[block // 512][1], 16 * (block % 512))
        for layer, piece in enumerate(pieces):
            tid = piece & 1023
            art = banks[tid // 512][0]
            for j in range(64):
                index = art[32 * (tid % 512) + j // 2] >> (4 * (j % 2)) & 15
                if layer >= 4 and not index:
                    continue
                x = (j % 8) ^ (7 if piece & 1024 else 0)
                y = (j // 8) ^ (7 if piece & 2048 else 0)
                tile.putpixel(
                    (x + 8 * (layer % 2), y + 8 * ((layer % 4) // 2)),
                    colors[(piece >> 12) * 16 + index],
                )
        return tile

    grid = game.layout(1837)[1]
    image = Image.new("RGB", (560, 176))
    for j in range(11):
        for i in range(35):
            (word,) = unpack_from("<H", grid, 2 * (76 * (j + 69) + i))
            image.paste(paint(word & 1023), (16 * i, 16 * j))
    return image.resize((1120, 352), Image.Resampling.NEAREST)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/porymap"))
    from campanha import Campaign

    panorama(Campaign(Path(sys.argv[1]).read_bytes())).save(sys.argv[2])
