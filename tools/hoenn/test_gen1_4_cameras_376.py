"""Preservação das câmeras, passagem de Surf e continuidade do cais de Lavender."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image

from gen1_4_downloads import rom_at_layer
from test_gen1_4_orla14 import index, ptr

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-cameras-376"
PROOFS = ROOT / "Aqui/apoio-a-cameras-376"
META = json.loads((MOD / "manifest.json").read_bytes())
BUILD = run_path(str(MOD / "montar.py"))
Campaign = BUILD["Campaign"]


def cell(game, lid, x, y):
    desc, data, *_ = game.layout(lid)
    return unpack_from("<H", data, 2 * (y * desc["width"] + x))[0]


def wood(z, name, phase, area, batch="depois"):
    # O azul das ondas muda com o quadro. Comparar posição e cor das tábuas.
    with Image.open(BytesIO(z.read(f"{batch}/{name}-{phase}.png"))) as frame:
        crop = frame.crop(area)
        return {(x, y): (r, g, b)
                for x in range(crop.width) for y in range(crop.height)
                for r, g, b in [crop.getpixel((x, y))]
                if r > b + 30 and g > b + 20}


class Lavender(TestCase):
    def test_cameras(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = BUILD["parent"](rom, ed)
                self.assertEqual(sha256(base).hexdigest(), META[ed]["parent_sha256"])
                self.assertEqual(BUILD["install"](base, ed), rom)
                self.assertEqual(BUILD["project"](base), rom)
                old, game = Campaign(base), Campaign(rom)
                before, after = index(old), index(game)
                self.assertEqual((len(before), len(after)), (53, 55))
                for key, dx, dy, count in [((90, 0), 22, 46, 54), ((96, 6), 15, -10, 16)]:
                    desc = game.layout(game.lids[key])[0]
                    cells = set()
                    for left, right, top, bottom, art in after.pop(ptr(game, key)):
                        for y in range(top, bottom + 1):
                            for x in range(left, right + 1):
                                self.assertFalse(0 <= x < desc["width"] and 0 <= y < desc["height"])
                                self.assertNotIn((x, y), cells)
                                cells.add((x, y))
                                tile = cell(old, 503, x + dx, y + dy) & 1023
                                self.assertNotEqual(tile, 0x12B)
                                self.assertEqual(art, (tile,) * 4)
                    self.assertEqual(len(cells), count)
                self.assertEqual(before, after)

    def test_surf_and_continue(self):
        path = [[96, 6, 8, 55, True, 1833],
                *([90, 0, 1, y, True, 1121] for y in range(6)),
                [90, 2, 0, 0, True, 1123]]
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOFS / (ed + ".zip")) as z:
                for batch, key in [("antes", "parent_sha256"), ("depois", "rom_sha256")]:
                    log = json.loads(z.read(batch + "/log.json"))
                    self.assertEqual(log["sha256"], META[ed][key])
                    steps = [["Continue", *path[0]]]
                    steps.extend(["S", *p] for p in path[1:])
                    if batch == "depois":
                        steps.append(["Continue", *path[-1]])
                    steps.append(["N", *path[-2]])
                    if batch == "depois":
                        steps.extend([["Continue", *path[-2]], ["O", *path[-2]]])
                    steps.extend(["N", *p] for p in reversed(path[:-2]))
                    self.assertEqual([s[:-1] for s in log["steps"]], steps)
                    saves = ["praia"] if batch == "antes" else ["cais", "canal"]
                    for name in saves:
                        data = z.read(f"{batch}/{name}.sav")
                        self.assertEqual(sha256(data).hexdigest(), log["saves"][name])
                for i in range(3):
                    for side, adjacent, area, size in [
                        (["praia", "volta0"], ["ida1", "volta1"], (2, 105, 30, 159), 1344),
                        (["ida6", "volta6", "canal", "recife"], ["ida7", "cais"], (2, 105, 95, 151), 3608),
                    ]:
                        x, y, u, v = area
                        moved = x, y - 16, u, v - 16
                        expected = wood(z, adjacent[0], i, moved)
                        self.assertEqual(len(expected), size)
                        self.assertFalse(wood(z, side[0], i, area, "antes"))
                        for name in side:
                            self.assertEqual(wood(z, name, i, area), expected)
                        self.assertEqual(wood(z, adjacent[1], i, moved), expected)

    def test_navigable_water_under_other_views(self):
        # Nas duas pendências a sobreposição ocorre dentro da grade navegável.
        for ed in ("Normal", "Hard"):
            game = Campaign(rom_at_layer(ROOT, ed, MOD.name))
            for water, land, value in [
                ((1161, 8, 9), (503, 23, 54), 0x32F3),
                ((1616, 0, 25), (717, 16, 3), 0x3116),
                ((1630, 16, 1), (717, 15, 3), 0x06E0),
            ]:
                self.assertEqual(cell(game, *water), 0x112B)
                self.assertEqual(cell(game, *land), value)
            with ZipFile(ROOT / f"Aqui/passagem-segura/{ed}.zip") as z:
                for name in ("Sea040-Coast23", "Sea495-Coast01"):
                    log = json.loads(z.read(f"candidato/{name}.json"))
                    self.assertEqual(log["rom"], META[ed]["parent_sha256"])
                    self.assertEqual([s[0] for s in log["steps"][1:]], list("SN" * 15))
            with ZipFile(PROOFS / (ed + ".zip")) as z:
                for name, steps, land in [("Sea040", "OLSN", 0x32F3), ("Sea495", "OOLLSN", 0x3116)]:
                    log = json.loads(z.read(f"sobreposicoes/{name}.json"))
                    self.assertEqual(log["sha256"], META[ed]["rom_sha256"])
                    rows = log["steps"]
                    self.assertEqual([r[0] for r in rows], ["inicio", *steps])
                    self.assertEqual(rows[0][1:7], rows[-1][1:7])
                    self.assertEqual([rows[i][-1] for i in (1, -2, -1)], [0x112B, land, 0x112B])
                    self.assertTrue(all(r[6] for r in rows))
                    if name == "Sea495":
                        self.assertEqual(rows[2][1:6], ["Sea509", 96, 4, 16, 1])
