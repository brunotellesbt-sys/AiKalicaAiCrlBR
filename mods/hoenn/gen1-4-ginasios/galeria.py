"""Comparar a geometria, os gráficos do cartucho e as capturas do mGBA."""

from pathlib import Path
from struct import unpack_from
from subprocess import run
from zipfile import ZipFile, ZIP_DEFLATED
import sys

from PIL import Image, ImageDraw

from montar import ROOT, HERE, parent
from campanha import Campaign
from gen1_4_downloads import rom_at_layer
from montar_plantas import room
from percursos import SPECS, ORIGINAL, geometry, leader
from plantas import layout
from revisar_tiles import read_map

NAMES = [
    "lavender",
    "lilycove",
    "ever-grande",
    "fallarbor",
    "slateport",
    "six-island",
    "three-island",
    "oak",
]


def render(game, i):
    key = 87, i
    _, w, h, *_ = SPECS[i]
    art = read_map((game, game), key, None)[1]
    grid = unpack_from(f"<{w*h}H", game.data, room(game.data, i)[0])
    tiles = {mid: art.image(mid) for mid in {word & 1023 for word in grid}}
    result = Image.new("RGB", (w * 16, h * 16))
    for j, word in enumerate(grid):
        result.paste(tiles[word & 1023], (16 * (j % w), 16 * (j // w)))
    return result


def plan(before):
    sheet = Image.new("RGB", (4 * 180, 2 * 210), "#11233c")
    draw = ImageDraw.Draw(sheet)
    for i, (_, w, h, _, eyes) in enumerate(ORIGINAL if before else SPECS):
        left, top = (
            180 * (i % 4) + (180 - w * 3) // 2,
            210 * (i // 4) + (210 - h * 3) // 2,
        )
        if before:
            cells, road, props, _ = layout(i)
            cells -= set(props)
        else:
            cells, road, _ = geometry(i)

        def dots(points, color, r=0):
            for x, y in points:
                a, b = left + 3 * x, top + 3 * y
                draw.rectangle((a - r, b - r, a + 2 + r, b + 2 + r), color)

        draw.rectangle((left, top, left + 3 * w - 1, top + 3 * h - 1), "#091726")
        dots(cells, "#72899d")
        dots(road, "#90f2de")
        dots([(x, y) for x, y, _ in eyes], "#ff9e60", 1)
        dots([leader(i)], "#ffe27a", 2)
        dots([(w // 2, h - 1)], "#ffffff", 1)
    return sheet


def gallery(dest, only_maps=False):
    dest.mkdir(exist_ok=True, parents=True)

    def pair(name):
        run(
            [
                sys.executable,
                ROOT / "tools/antes_depois.py",
                dest / f"{name}.png",
                "--par",
                *[src / f"{name}-{mode}.png" for mode in ("antes", "depois")],
            ],
            check=True,
        )

    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp:
        src = Path(tmp)
        if not only_maps:
            with ZipFile(HERE / "provas/Normal.zip") as proofs:
                for i, name in enumerate(NAMES):
                    for view in ("entrada", "lider"):
                        for mode in ("antes", "depois"):
                            (src / f"{name}-{view}-{mode}.png").write_bytes(
                                proofs.read(f"{mode}/{i}-{view}.png")
                            )
                        pair(f"{name}-{view}")
        data = rom_at_layer(ROOT, "Normal", HERE.name)
        for mode in ("antes", "depois"):
            before = mode == "antes"
            game = Campaign(parent(data, "Normal") if before else data)
            plan(before).save(src / f"plantas-{mode}.png")
            for i, name in enumerate(NAMES):
                render(game, i).save(src / f"{name}-mapa-{mode}.png")
        for name in NAMES:
            pair(f"{name}-mapa")
        pair("plantas")
        with ZipFile(dest / "originais.zip", "w", ZIP_DEFLATED) as z:
            for p in sorted(src.iterdir()):
                z.writestr(p.name, p.read_bytes())


if __name__ == "__main__":
    gallery(Path(sys.argv[1]), "--mapas" in sys.argv)
