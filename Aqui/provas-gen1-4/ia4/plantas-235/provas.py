"""Validate both mGBA runs and build the proof sheets from unmodified game frames."""

import argparse
import json
import struct
import zipfile
from hashlib import sha256
from pathlib import Path

from alternativas import AISLES, secondary
from jogar import SPECS
from montar_plantas import EDITIONS, room
from montar_plantas import HERE as PACK
from percorrer import plan
from PIL import Image, ImageDraw, ImageFont
from plantas import layout, leader, ray, steps
from test_gen1_4_plantas import check_garden, check_room, distinct

HERE = Path(__file__).resolve().parent
INFO = json.loads((PACK / "manifest.json").read_text())
TOWNS = (
    "Lavender",
    "Lilycove",
    "Ever Grande",
    "Fallarbor",
    "Slateport",
    "Six Island",
    "Three Island",
    "Pallet",
)
PAPER = "#f6f4ee"
INK = "#142d39"
BLUE = "#1371cc"
GREEN = "#008063"
ORANGE = "#a53c16"
VIOLET = "#883785"


def title(p, xy, s, size=17, color=INK, anchor="lm"):
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    p.text(xy, s, font=font, fill=color, anchor=anchor)


def chart(data, old, out):
    image = Image.new("RGB", (1620, 1130), PAPER)
    draw = ImageDraw.Draw(image)
    title(
        draw,
        (36, 38),
        "Ginásios extras   /   "
        + ("Antes    #245" if old else "Novos percursos    #235"),
        31,
    )
    for j, (s, color) in enumerate(
        [
            ("Percurso", BLUE),
            ("Alcance", GREEN),
            ("Abordagem", ORANGE),
            ("Líder", VIOLET),
        ]
    ):
        title(draw, (950 + 165 * j, 40), s, 19, color)
    for i, (name, w, h, path, _) in enumerate(SPECS):
        ox = 24 + i % 4 * 398
        oy = 78 + i // 4 * 520
        title(draw, (ox, oy + 14), f"87.{i}   {name}    /    {TOWNS[i]}", 18)
        board = oy + 42
        draw.rounded_rectangle((ox, board, ox + 378, board + 458), 7, fill=INK)

        def pos(x, y, ox=ox, w=w, board=board, h=h):
            return ox + 189 + 6 * x - 3 * (w - 1), board + 229 + 6 * y - 3 * (h - 1)

        grid, actors, _ = room(data, i)
        for k, t in enumerate(struct.unpack_from(f"<{w * h}H", data, grid)):
            if not t & 0xC00:
                x, y = pos(k % w, k // w)
                draw.rectangle((x - 3, y - 3, x + 2, y + 2), fill="#ffffff")
        if old:
            path = plan(name)["marked_route"]
        dots = []
        for j in range(4):
            a = actors + 24 * (2 + j)
            x, y = struct.unpack_from("<hh", data, a + 4)
            points = ray(x, y, data[a + 9])
            dots.append(points[2])
            draw.line([pos(*p) for p in [(x, y), *points]], GREEN, 4)
        draw.line([pos(*p) for p in path], BLUE, 4)
        for j, k in enumerate(dots):
            x, y = pos(*k)
            draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=ORANGE)
            title(draw, (x, y - 1), str(j + 1), 12, "white", "mm")
        x, y = pos(*struct.unpack_from("<hh", data, actors + 4))
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=VIOLET)
        x, y = pos(*path[0])
        draw.polygon([(x, y - 6), (x - 7, y + 6), (x + 7, y + 6)], fill=BLUE)
    image.save(out / ("antigas.png" if old else "plantas.png"))


def sheets(folder, out):
    a = Image.new("RGB", (1536, 812), PAPER)
    d = ImageDraw.Draw(a)
    title(d, (30, 34), "Fallarbor   /   87.3     •     posição (22, 52)", 28)
    for j, (name, f) in enumerate(
        [
            ("Antes   /   #245", "antes/11.png"),
            ("Agora   /   #235", "depois235/11.png"),
            ("Após SAVE e Continue", "lados/foto11-continue.png"),
        ]
    ):
        x = 30 + j * 500
        title(d, (x, 84), name, 20)
        for i, ed in enumerate(EDITIONS):
            y = 111 + i * 350
            a.paste(
                Image.open(folder / ed / f).resize(
                    (480, 320), Image.Resampling.NEAREST
                ),
                (x, y),
            )
            title(d, (x, y + 331), ed, 15)
    a.save(out / "11.png")
    for file, indices in [("entradas", "entrada"), ("arenas", "arena")]:
        a = Image.new("RGB", (1510, 920), PAPER)
        d = ImageDraw.Draw(a)
        title(
            d,
            (24, 30),
            ("Entradas" if file == "entradas" else "Arenas")
            + "   /   antes e depois em cada linha",
            25,
        )
        for i, (name, *_) in enumerate(SPECS):
            y = 58 + i % 4 * 214
            x = 22 + i // 4 * 744
            title(d, (x, y + 17), name, 17)
            for j, sub in enumerate(("antes", "depois235")):
                a.paste(
                    Image.open(folder / "Normal" / sub / f"{i}-{indices}.png").resize(
                        (264, 176), Image.Resampling.NEAREST
                    ),
                    (x + 156 + 280 * j, y),
                )
        a.save(out / f"{file}.png")


def verify(a):
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        data = (a.roms / name).read_bytes()
        old = (a.base / name).read_bytes()
        before, after = (sha256(k).hexdigest() for k in (old, data))
        assert before == INFO[ed]["parent_sha256"] and after == INFO[ed]["rom_sha256"]
        folder = a.runs / ed
        battery = sha256((folder / "circuito.sav").read_bytes()).hexdigest()

        def read(f, folder=folder):
            return json.loads((folder / f).read_text())

        for sub, digest in [("antes", before), ("depois235", after)]:
            assert read(f"{sub}/rom.json")["sha256"] == digest
            for i in range(8):
                for angle in ["mapa", "porta", "entrada", "arena"]:
                    assert (folder / sub / f"{i}-{angle}.png").exists()
        for i, count in [(1, 6), (3, 9), (6, 6)]:
            tests = read(f"lados/{i}.json")
            assert tests["sha256"] == after and len(tests["contacts"]) == count
        for i in (1, 3):
            try:
                check_garden(old, i)
            except ValueError as e:
                assert str(e) == "foreign floor"
            else:
                raise AssertionError("The old floor should fail")
        for i in range(9):
            trial = read(f"legado/{i}.json")
            assert (trial["old_sha256"], trial["sha256"]) == (before, after)
            assert trial["next"] != trial["landing"]
        assert not distinct([plan(item[0])["marked_route"] for item in SPECS])
        if not a.sheets:
            assert distinct(
                [read(f"percurso/{i}-route.json")["path"] for i in range(8)]
            )
        for i, (key, _w, h, route, _gates) in enumerate(SPECS):
            check_room(data, i)
            assert tuple(plan(key)["leader"]) == leader(i)
            if a.sheets:
                continue
            run = read(f"percurso/{i}-route.json")
            sight = read(f"percurso/{i}-sight.json")
            assert run["battery"] == sight["battery"] == battery
            assert run["rom_sha256"] == sight["rom_sha256"] == after
            assert run["leader"] == 1760 + i and run["reward_after_outside_continue"]
            assert [tuple(p) for p in run["path"][1:]] == route[1:]
            assert run["steps"] == len(steps([tuple(k) for k in run["path"]])) - 1
            assert run["steps"] == run["back"] + run["path"][0][1] - (h - 2)
            for trial, dist in [(run["students"], 3), (sight["sight"], 6)]:
                assert [t["trainer"] for t in trial] == list(
                    range(1769 + i * 4, 1773 + i * 4)
                )
                for j, t in enumerate(trial):
                    assert t["distance"] == dist
                    pos = t["trigger"] if dist == 3 else t["detected_at"]
                    assert tuple(pos) == ray(*layout(i)[3][j])[dist - 1]
            if i in AISLES:
                alt = read(f"alternativas/{i}.json")
                assert alt["sha256"] == after
                assert (
                    alt["start_save"]
                    == sha256(
                        (folder / f"percurso/{i}-volta.sav").read_bytes()
                    ).hexdigest()
                )
                assert [tuple(p) for p in alt["path"]] == secondary(i)
                assert alt["returned"] == run["returned"]
            print(ed, key, run["steps"], run["back"], run["save"])
        if ed == "Normal":
            chart(data, False, a.out)
            chart(old, True, a.out)
    sheets(a.runs, a.out)
    if a.sheets:
        return
    with zipfile.ZipFile(a.out / "provas.zip", "w") as z:
        for ed in EDITIONS:
            start = f"{ed}/circuito.sav"
            z.writestr(
                zipfile.ZipInfo(start),
                (a.runs / start).read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )
            for sub in [
                "antes",
                "depois235",
                "legado",
                "lados",
                "percurso",
                "alternativas",
            ]:
                for f in sorted((a.runs / ed / sub).iterdir()):
                    if f.suffix not in {".png", ".json", ".sav"} or "falha" in f.name:
                        continue
                    item = zipfile.ZipInfo(f.relative_to(a.runs).as_posix())
                    z.writestr(
                        item,
                        f.read_bytes(),
                        compress_type=zipfile.ZIP_DEFLATED,
                        compresslevel=9,
                    )
        print("Arquivos", len(z.namelist()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "roms", "runs"):
        p.add_argument(k, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--sheets", action="store_true")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    verify(args)
