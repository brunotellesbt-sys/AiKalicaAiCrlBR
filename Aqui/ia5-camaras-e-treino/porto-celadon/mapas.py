"""Gerar mapas inteiros e aproximações com os bancos exportados pelo Porymap."""

from pathlib import Path
from PIL import Image
from functools import lru_cache
from struct import unpack_from
from zipfile import ZIP_DEFLATED, ZipFile
import json, sys


def look(lid, project):
    layouts = json.loads((project / "data/layouts/layouts.json").read_bytes())["layouts"]
    layout = next(k for k in layouts if k["id"] == f"LAYOUT_J{lid}")
    w, h = layout["width"], layout["height"]
    grid = (project / layout["blockdata_filepath"]).read_bytes()
    tiles, images, pal = b"", [], []
    for bank in ["primary", "secondary"]:
        p = project / "data/tilesets" / bank / layout[bank + "_tileset"][9:].lower()
        tiles += (p / "metatiles.bin").read_bytes()
        images.append(Image.open(p / "tiles.png"))
        for i in range(6) if bank == "primary" else range(6, 13):
            pal.append(
                [
                    tuple(map(int, t.split()))
                    for t in (p / "palettes" / f"{i:02}.pal").read_text().splitlines()[3:]
                ]
            )

    @lru_cache(None)
    def tile(mid):
        mid = mid & 1023
        im = Image.new("RGB", (16, 16), "#29333d")
        for i, el in enumerate(unpack_from("<8H", tiles, mid * 16)):
            n = el & 511
            bank = (el >> 9) & 1
            pa = el >> 12
            if pa >= len(pal):
                continue
            for x in range(8):
                for y in range(8):
                    v = images[bank].getpixel(
                        (
                            8 * (n % 16) + (7 - x if el & 1024 else x),
                            8 * (n // 16) + (7 - y if el & 2048 else y),
                        )
                    )
                    if i < 4 or v:
                        im.putpixel((8 * (i % 2) + x, 8 * ((i // 2) % 2) + y), pal[pa][v])
        return im

    return [list(unpack_from(f"<{w}H", grid, y * w * 2)) for y in range(h)], tile


def render(rows, tile):
    im = Image.new("RGB", (16 * len(rows[0]), 16 * len(rows)))
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            im.paste(tile(v & 1023), (16 * x, 16 * y))
    return im


def scene(project, key):
    name, lid = json.loads((project / "journey/origem.json").read_bytes())["mapas"][key]
    layer = render(*look(lid, project))
    objects = json.loads((project / "data/maps" / name / "map.json").read_bytes())["object_events"]
    for npc in objects:
        gfx = npc["graphics_id"].split("_")[-1]
        path = project / f"graphics/object_events/J{gfx}.png"
        if path.is_file():
            frame = Image.open(path).convert("RGBA")
            layer.paste(
                frame, (npc["x"] * 16 + 8 - frame.width // 2, npc["y"] * 16 + 16 - frame.height), frame
            )
    return layer


def main(old, new, out):
    out.mkdir(parents=True, exist_ok=True)
    for key, name in [("37.6", "celadon"), ("37.5", "vermilion")]:
        scene(old, key).save(out / (name + "-antes.png"))
        scene(new, key).save(out / (name + ".png"))
    scene(new, "96.10").save(out / "barqueiro.png")
    port = scene(new, "96.9")
    port.save(out / "canal.png")
    close = port.crop((4 * 16, 0, 34 * 16, 22 * 16))
    close.resize((close.width * 2, close.height * 2), 0).save(out / "porto.png")
    with ZipFile(out / "mgba.zip", "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for ed in ["Normal", "Hard"]:
            folder = Path(sys.argv[4]) / ed
            for path in sorted(folder.rglob("*")):
                if path.is_file() and path.name != "erro.png":
                    z.write(path, ed + "/" + path.relative_to(folder).as_posix())


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
