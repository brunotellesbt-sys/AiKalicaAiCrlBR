"""Conexões, recifes e alternativas por Surf nas duas edições da campanha."""

from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack
import sys
from unittest import TestCase

from zipfile import ZipFile

from PIL import Image

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-sul-hoenn"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
import atlas_journey as atlas

build = run_path(str(MOD / "montar.py"))
LOWER = build["LOWER"]


def rows(game, key):
    desc, raw, *_ = game.layout(game.lids[key])
    return list(iter_unpack(f"<{desc['width']}H", raw))


def surf(game):
    """Percorrer apenas a água livre das rotas de acesso, sem atravessar NPCs."""
    keys = [(0, n) for n in (43, 44, 45, 46, 8, 15)]
    keys.extend(
        [(0, 41), (93, 97), (93, 99), (94, 3), (94, 39), (93, 82), (93, 83), (94, 59)]
    )
    keys.extend(
        (94, n) for n in (25, 27, 49, 50, 51, 52, 66, 88, 62, 65, 67, 68, 64, 61, 54, 0)
    )
    reverse = {game.ids[k]: k for k in keys}
    tiles = {k: rows(game, k) for k in keys}
    links, occupied = {}, set()
    for k in keys:
        m = game.map(k)
        links[k] = [
            (e["direction"], e["offset"], reverse[e["map"]])
            for e in m["connections"] or []
            if e["map"] in reverse
        ]
        occupied.update((*k, e["x"], e["y"]) for e in m["object_events"])

    def adjacent(p):
        k, x, y = p[:2], *p[2:]
        for side, dx, dy in (
            ("up", 0, -1),
            ("down", 0, 1),
            ("left", -1, 0),
            ("right", 1, 0),
        ):
            u, v = x + dx, y + dy
            if 0 <= u < len(tiles[k][0]) and 0 <= v < len(tiles[k]):
                yield (*k, u, v)
                continue
            for direction, offset, other in links[k]:
                if side != direction:
                    continue
                target = tiles[other]
                u = (0 if dx > 0 else len(target[0]) - 1) if dx else x - offset
                v = (0 if dy > 0 else len(target) - 1) if dy else y - offset
                if 0 <= u < len(target[0]) and 0 <= v < len(target):
                    yield (*other, u, v)

    start = (0, 46, 29, 36)
    known, queue = {start}, deque([start])
    while queue:
        for point in adjacent(queue.popleft()):
            if point in occupied or point in known:
                continue
            if (tiles[point[:2]][point[3]][point[2]] & 0xFC00) == 0x1000:
                known.add(point)
                queue.append(point)
    return known


class SulHoenn(TestCase):
    def test_cameras(self):
        # As faixas de mar nas duas pontas da câmera ficam fora do sprite.
        # Uma entrada com o banco errado troca azul por amarelo nessas faixas.
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                data = rom_at_layer(ROOT, ed, MOD.name)
                for tag, raw in (
                    ("antes", build["parent"](data, ed)),
                    ("depois", data),
                ):
                    run = json.loads(z.read(f"{tag}/run.json"))
                    self.assertEqual(run["sha256"], sha256(raw).hexdigest())
                    for photo in ("oeste", "leste", "norte-oeste", "norte-leste"):
                        north = photo.startswith("norte")
                        self.assertEqual(run[photo], [94, 52, 0, 1 if north else 6])
                        with (
                            z.open(f"{tag}/{photo}.png") as file,
                            Image.open(file) as im,
                        ):
                            strip = im.crop(
                                (0, 0, 240, 56) if north else (0, 98, 240, 160)
                            )
                            red, _, blue = strip.split()
                            flowers = sum(
                                r > b for r, b in zip(red.tobytes(), blue.tobytes())
                            )
                        self.assertEqual(flowers > 0, tag == "antes", photo)

    def test_travessias(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                run = json.loads(z.read("depois/run.json"))
                steps = run["steps"]
                for i in range(6):
                    for a, b, direction, back in (
                        ([0, 41, 61 + i, 79], [93, 82, 1 + i, 0], "D", "U"),
                        ([0, 45, 27 + i, 39], [94, 59, 16 + i, 0], "D", "U"),
                        ([94, 59, 31, i], [94, 49, 0, 9 + i], "R", "L"),
                    ):
                        self.assertIn([a, direction, b], steps)
                        self.assertIn([b, back, a], steps)
                for name, position in [
                    ("126", [117, 89]),
                    ("89", [118, 89]),
                    ("curva", [114, 98]),
                    ("91", [116, 98]),
                ]:
                    for zoom in (1, 2):
                        self.assertEqual(run[f"{name}atlas-{zoom}x-GPS"], position)
                # A base travava ao trocar o banco primário pela sétima vez.
                left, right = [94, 59, 31, 2], [94, 49, 0, 11]
                crossings = [[right, "L", left], [left, "R", right]] * 15
                self.assertTrue(
                    any(steps[i : i + 30] == crossings for i in range(len(steps) - 29))
                )
                with z.open("antes/travessia7.png") as file, Image.open(file) as im:
                    self.assertGreater(
                        dict((rgb, n) for n, rgb in im.getcolors()).get((0, 0, 255), 0),
                        35000,
                    )
                with z.open("depois/travessia30.png") as file, Image.open(file) as im:
                    # Sete recifes à esquerda em y=8. A água sozinha tem até quatro cores.
                    for x in range(0, 112, 16):
                        self.assertGreater(
                            len(im.crop((x, 16, x + 16, 48)).getcolors()), 4
                        )

    def test_pair(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
                parent = build["parent"](data, ed)
                self.assertEqual(build["install"](parent, ed), data)
                old, game = Campaign(parent), Campaign(data)
                removed = {game.ids[k] for k in LOWER}
                for k in (
                    *LOWER,
                    (94, 59),
                    (0, 45),
                    (0, 46),
                    (94, 49),
                    (0, 43),
                    (0, 8),
                ):
                    before = old.map(k)["connections"] or []
                    skip = set(removed)
                    if k in ((0, 43), (0, 8)):
                        skip.add(game.ids[(0, 8) if k == (0, 43) else (0, 43)])
                    expected = (
                        []
                        if k in LOWER
                        else [e for e in before if e["map"] not in skip]
                    )
                    self.assertEqual(game.map(k)["connections"] or [], expected)
                for src, dst in [((94, 56), (0, 46)), ((94, 58), (0, 45))]:
                    obj = old.map(src)["object_events"][0]
                    moved = game.map(dst)["object_events"][-1]
                    for attr in (
                        "script",
                        "flag",
                        "trainer_type",
                        "graphics_id",
                        "movement_type",
                    ):
                        self.assertEqual(obj[attr], moved[attr])
                    self.assertFalse(game.map(src)["object_events"])
                for y in range(1, 7):
                    self.assertEqual(rows(game, (94, 52))[y], (0x1170,))
                for k, x in [((0, 43), 119), ((0, 8), 0)]:
                    self.assertTrue(all(row[x] != 0x1170 for row in rows(game, k)))
                self.assertEqual(rows(game, (0, 46))[39][17:], (0x15F9,) * 43)
                self.assertEqual(
                    rows(game, (0, 45))[39][:42],
                    (0x15F9,) * 27 + (0x1170,) * 6 + (0x15F9,) * 9,
                )
                for k, y, start in [
                    ((0, 41), 78, 61),
                    ((0, 41), 79, 61),
                    ((93, 82), 0, 1),
                ]:
                    self.assertEqual(
                        rows(game, k)[y][start - 1 : start + 7],
                        (0x15F9,) + (0x1170,) * 6 + (0x15F9,),
                    )
                for k, other, direction, offset in [
                    ((0, 41), (93, 82), "down", 60),
                    ((93, 82), (0, 41), "up", -60),
                ]:
                    self.assertEqual(
                        game.map(k)["connections"],
                        old.map(k)["connections"]
                        + [
                            dict(
                                direction=direction, offset=offset, map=game.ids[other]
                            )
                        ],
                    )
                bend = rows(game, (94, 59))
                for row in bend[:6]:
                    self.assertEqual(row[15:], (0x15F9,) + (0x1170,) * 16)
                self.assertEqual(bend[6][15:], (0x15F9,) * 17)
                self.assertEqual(
                    [row[0] for row in rows(game, (94, 49))[9:15]], [0x112B] * 6
                )
                reached = surf(game)
                for pt in (
                    (0, 41, 63, 77),
                    (93, 82, 3, 1),
                    (94, 59, 16, 3),
                    (0, 8, 3, 76),
                    (0, 43, 118, 28),
                    (0, 45, 30, 38),
                    (94, 49, 1, 11),
                    (94, 66, 4, 0),
                    (94, 52, 0, 6),
                    (0, 8, 17, 79),
                    (0, 46, 38, 28),
                    (0, 45, 16, 26),
                ):
                    self.assertTrue(pt in reached, pt)
                for key in ((94, 88), (0, 15)):
                    self.assertTrue(any(p[:2] == key for p in reached))
                for z in (1, 2):
                    chart = atlas.read(data, z)
                    for y, start, end, color in [
                        (99, 96 * z, 118 * z, 1),
                        (96, 129 * z, 133 if z == 1 else 265, 1),
                        (98, 106 * z, 129 * z, 2),
                        (89, 117 * z, 128 * z, 2),
                    ]:
                        for j in range(y * z, (y + 1) * z):
                            i = 224 * z * j
                            self.assertEqual(
                                chart[i + start : i + end],
                                bytes([color]) * (end - start),
                            )
