"""Reproduzir somente a camada histórica #404. A 129 foi retificada pelo autor.

A entrega atual é verificada por tools/stability/decisoes.py.
"""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = "gen1-4-surf-403"
MOD = ROOT / "mods/hoenn" / LAYER
M = run_path(str(MOD / "montar.py"))
Campaign = M["Campaign"]


class Surf403(TestCase):
    def test_pair(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                data = rom_at_layer(ROOT, edition, LAYER)
                base = M["parent"](data, edition)
                self.assertEqual(M["install"](base, edition), data)
                game, old = Campaign(data), Campaign(base)
                self.assertEqual(game.headers, old.headers)
                self.check_field(game, old)
                self.check_atlas(data, base)
                self.check_emulator(edition, data, base)

    def check_field(self, game, old):
        def rows(key, g=game):
            desc, raw, *_ = g.layout(g.lids[key])
            w = desc["width"]
            return [
                unpack_from(f"<{w}H", raw, y * 2 * w) for y in range(desc["height"])
            ]

        def edge(key, direction, offset, dest):
            self.assertIn(
                (direction, offset, game.ids[dest]),
                [
                    (item["direction"], item["offset"], item["map"])
                    for item in game.map(key)["connections"]
                ],
            )

        city = rows((37, 5))
        self.assertEqual(city[0][12:21], (0x112B,) * 8 + (0x112C,))
        self.assertEqual(city[0][21:], rows((37, 5), old)[0][21:])
        self.assertEqual(city[36][22:25], (0x5C8, 0x5C9, 0x5CA))
        for y in (37, 38):
            self.assertEqual(city[y][3:45], (0x112B,) * 42)
        self.assertEqual(city[39][3:45], (0x1643,) * 42)
        for x in (16, 34, 36):
            for y in range(33, 39):
                self.assertEqual(city[y][x], 0x112B)
        for key in ((37, 5), (37, 24), (37, 29), (96, 9)):
            self.assertEqual(game.map(key), old.map(key))
        for key in ((37, 24), (37, 29), (96, 9), (94, 49), (94, 74), (94, 67), (0, 45)):
            self.assertEqual(rows(key), rows(key, old))
        self.assertEqual(rows((94, 27)), rows((94, 27), old)[:24])
        route, jn, bay = (0, 44), (94, 25), (94, 62)
        for key, direction, offset, other in (
            (route, "down", 47, bay),
            (route, "right", 24, jn),
            (jn, "down", -33, bay),
            (bay, "down", 33, (94, 74)),
        ):
            edge(key, direction, offset, other)
            edge(other, {"down": "up", "right": "left"}[direction], -offset, key)
        self.assertIn("dive", [c["direction"] for c in game.map(route)["connections"]])
        sea = 0x1170
        self.assertEqual(rows(route)[39][48:79], (sea,) * 31)
        self.assertEqual(rows(bay)[0][1:32], (sea,) * 31)
        self.assertEqual(rows(bay)[0][34:40], (sea,) * 6)
        for y in range(7, 13):
            self.assertEqual(rows(route)[y + 24][79], sea)
            self.assertEqual(rows(jn)[y][0], sea)
        for y in range(7):
            self.assertEqual(rows(bay)[y][1:40], (sea,) * 39)

    def check_atlas(self, data, base):
        atlas = M["atlas"]
        for z in (1, 2):
            pixels = atlas.read(base, z)
            for y in range(96 * z, 97 * z):
                start = 224 * z * y + 119 * z
                pixels[start : start + 9 * z] = bytes([2]) * (9 * z)
            self.assertEqual(pixels, atlas.read(data, z))
        digest = sha256(atlas.chart(data)).hexdigest()
        self.assertEqual(
            digest, json.loads((MOD / "manifest.json").read_bytes())["atlas_sha256"]
        )

    def check_emulator(self, ed, data, base):
        with ZipFile(ROOT / f"Aqui/estabilidade-b/surf-403/{ed}.zip") as z:
            before = json.loads(z.read("antes/campo.json"))
            after = json.loads(z.read("depois/campo.json"))
            for phase, record, rom in (
                ("antes", before, base),
                ("depois", after, data),
            ):
                self.assertEqual(record["rom"], sha256(rom).hexdigest())
                self.assertFalse(record["erros_de_alocacao"])
                for key in record["atlas"]:
                    self.assertTrue(z.read(f"{phase}/{key}.png").startswith(b"\x89PNG"))
            for key in ("norte", "oeste", "barco", "leste129", "sul129"):
                a, b = before["testes"][key], after["testes"][key]
                self.assertEqual(a["comandos"], b["comandos"])
                first, last = a["percurso"]
                self.assertEqual(first, last)
                self.assertEqual(first, b["percurso"][0])
                self.assertNotEqual(first, b["percurso"][1])
            self.assertEqual(
                {k: len(v) for k, v in after["faixas"].items()},
                dict(norte=9, leste=6, sul=31, curva=6),
            )
            for group in after["faixas"].values():
                for pos, dest, back in group:
                    self.assertEqual(pos, back)
                    self.assertNotEqual(pos[:2], dest[:2])
            for key, steps, points in (
                (
                    "cais",
                    82,
                    [
                        [96, 9, 51, 61],
                        [37, 5, 16, 38],
                        [37, 5, 34, 38],
                        [37, 29, 0, 12],
                    ],
                ),
                (
                    "curva",
                    67,
                    [[0, 44, 78, 33], [94, 25, 0, 9], [94, 62, 4, 0], [0, 44, 51, 38]],
                ),
            ):
                path = after["testes"][key]["percurso"]
                self.assertEqual(len(path), steps + 1)
                self.assertEqual(
                    path, after["testes"][key + "-volta"]["percurso"][::-1]
                )
                for p in points:
                    self.assertIn(p, path)
            self.assertEqual(len(after["bateria"]), 8)
            for name, save in after["bateria"].items():
                self.assertEqual(save["celulas"], 210)
                self.assertNotEqual(save["posicao"], save["destino"])
                self.assertTrue(
                    z.read(f"depois/continue-{name}.png").startswith(b"\x89PNG")
                )
            for zoom in ("1x", "2x"):
                self.assertEqual(after["atlas"]["sul129-atlas-" + zoom], [125, 96])
