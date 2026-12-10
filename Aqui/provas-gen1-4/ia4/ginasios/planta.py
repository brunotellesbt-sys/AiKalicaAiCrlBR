"""Draw collision masks and controller paths from the tested release and evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
from percorrer import GEOMETRY, ROMS, plan

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mapas"))
from portas import Cart


def draw(rom, results, output):
    data = rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha in ROMS.values()
    cart = Cart(data)
    sheet = Image.new("RGB", (1060, 784), "#faf9f5")
    pen = ImageDraw.Draw(sheet)
    regular = ImageFont.truetype("DejaVuSans.ttf", 14)
    bold = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    pen.text((18, 12), "Ginásios extras · Gen 1–4", fill="#212c37", font=bold)
    pen.text(
        (18, 40),
        "Piso livre em branco, rota em azul, abordagem em laranja e líder em violeta.",
        fill="#30383e",
        font=regular,
    )
    for i, key in enumerate(GEOMETRY):
        record = json.loads((results / (key.lower() + ".json")).read_text())
        assert record["rom_sha256"] == sha and record["interior"] == [87, i]
        desc = cart.room((87, i))
        w, h = desc[:2]
        scale = 4
        col = (i % 4) * 262 + 12
        top = (i // 4) * 352 + 78
        left = col + (250 - w * scale) // 2
        pen.text((col, top), key.title(), font=bold, fill="#253746")
        y0 = top + 32
        for y in range(h):
            for x in range(w):
                if not cart.walkable(desc, x, y):
                    pen.rectangle(
                        (
                            left + scale * x,
                            y0 + scale * y,
                            left + scale * x + 3,
                            y0 + scale * y + 3,
                        ),
                        fill="#b1babe",
                    )

        def point(p):
            return left + scale * p[0] + 2, y0 + scale * p[1] + 2

        pen.line([point(p) for p in record["walked_route"]], fill="#00769a", width=3)
        for st in record["students"]:
            x, y = point(st["trigger"])
            pen.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#b94e0c")
        x, y = point(plan(key)["leader"])
        pen.rectangle((x - 4, y - 4, x + 4, y + 4), fill="#702675")
    sheet.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("rom", "results", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    draw(args.rom, args.results, args.output)
