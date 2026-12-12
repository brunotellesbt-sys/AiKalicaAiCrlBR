"""Draw collision masks and controller paths from the tested release and evidence."""

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from percorrer import GEOMETRY, ROMS, plan
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mapas"))
from portas import Cart


def sightlines(cart, index, record):
    # Read the trainer objects directly, independent of the source floor plan.
    data = cart.data
    header = cart.ptr(cart.ptr(0x1516C90 + 4 * 87) + 4 * index)
    events = cart.ptr(header + 4)
    assert data[events] == 6
    actors = cart.ptr(events + 4)
    room = cart.room((87, index))
    used = {tuple(point[:2]) for point in room[3]}
    used.add(tuple(record["walked_route"][0]))
    rays = []
    for j, (student, limit) in enumerate(
        zip(record["students"], record["sight"], strict=True)
    ):
        off = actors + 24 * (2 + j)
        x, y = struct.unpack_from("<hh", data, off + 4)
        assert data[off] == 3 + j and data[off + 12] == 1 and data[off + 14] == 6
        dx, dy = {7: (0, -1), 8: (0, 1), 9: (-1, 0), 10: (1, 0)}[data[off + 9]]
        ray = [(x + n * dx, y + n * dy) for n in range(1, 7)]
        assert student["trainer"] == limit["trainer"] == 1769 + 4 * index + j
        assert tuple(student["trainer_before"]) == (x, y)
        assert (
            tuple(student["trigger"]) == ray[2]
            and tuple(limit["detected_at"]) == ray[5]
        )
        assert used.isdisjoint(ray) and all(cart.walkable(room, *p) for p in ray)
        assert not cart.walkable(room, x + 7 * dx, y + 7 * dy)
        used.update(ray)
        rays.append(((x, y), ray[-1]))
    assert len(rays) == 4
    return rays


def draw(rom, results, output, *, lavaridge=False):
    data = rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if lavaridge:
        from revisao import MANIFEST

        assert sha in {release["target"] for release in MANIFEST.values()}
    else:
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
    if lavaridge:
        pen.text(
            (18, 60),
            "Verde indica as seis casas de visão de cada treinador.",
            fill="#126854",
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

        def point(p, left=left, y0=y0, scale=scale):
            return left + scale * p[0] + 2, y0 + scale * p[1] + 2

        pen.line([point(p) for p in record["walked_route"]], fill="#00769a", width=3)
        if lavaridge:
            for origin, end in sightlines(cart, i, record):
                pen.line((point(origin), point(end)), fill="#06836b", width=2)
                pen.ellipse(
                    (
                        point((origin[0] - 1, origin[1] - 1)),
                        point((origin[0] + 1, origin[1] + 1)),
                    ),
                    fill="#126854",
                )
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
    parser.add_argument("--lavaridge", action="store_true")
    args = parser.parse_args()
    draw(args.rom, args.results, args.output, lavaridge=args.lavaridge)
