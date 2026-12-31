"""Oeste da Rota 114, balsa de Cinnabar e passagem única pela Rota 104."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image
from test_gen1_4_retornos_376 import verify_pair

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-passagem-fallarbor"
PROOF = ROOT / "Aqui/passagem-fallarbor"
Coast = run_path(str(ROOT / "Aqui/provas-gen1-4/ia3/rota114/costa.py"))["Coast"]
METADATA = json.loads((MOD / "manifest.json").read_bytes())
SAVES = {
    "rocha": ((96, 7, 5, 11), (96, 7, 14, 9)),
    "foz": ((96, 7, 62, 9), (96, 7, 14, 9)),
    "canal": ((96, 8, 3, 30), (96, 8, 3, 23)),
    "sul": ((92, 69, 3, 0), (92, 69, 3, 1)),
    "cais": ((91, 60, 2, 1), (91, 60, 2, 2)),
    "enseada": ((93, 93, 30, 26), (93, 93, 30, 26)),
}


class Passagem(TestCase):
    def test_roms(self):
        mod = run_path(str(MOD / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed), ZipFile(PROOF / (ed + ".zip")) as files:
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = mod["parent"](rom, ed)
                self.assertEqual(mod["install"](base, ed), rom)
                proof = json.loads(files.read("viagem.json"))
                self.assertEqual(sha256(rom).hexdigest(), proof["rom_sha256"])
                self.assertEqual(METADATA[ed]["parent_sha256"], proof["parent_sha256"])
                c = Coast(rom)
                self.terrain(c)
                self.journey(c, proof)
                self.port(files)
                for name, (old, new) in SAVES.items():
                    verify_pair(
                        files.read(name + "-antes.sav"),
                        files.read(name + "-depois.sav"),
                        old,
                        new,
                    )

    def terrain(self, c):
        self.assertEqual(c.layout(96, 7)[3], [(4, -8, 0, 29), (2, 10, 96, 8)])
        self.assertEqual(c.layout(96, 8)[3], [(1, -10, 96, 7), (2, -1, 92, 2)])
        self.assertNotIn((2, 1, 96, 8), c.layout(92, 69)[3])
        for y in range(16, 19):
            self.assertEqual(c.step((0, 29, 0, y), "L"), (96, 7, 23, y - 8))
        for x in range(1, 6):
            self.assertEqual(c.step((96, 8, x, 0), "U"), (92, 2, x + 1, 7))
        # Três antigos separadores, inclusive as duas filas da foto em (30,26).
        for y in range(50, 66):
            if y < 59:
                g, n, end, row, left = 93, 93, 31, y - 27, 15
            else:
                g, n, end, row, left = 94, 16, 23, y - 59, 7
            self.assertEqual(c.step((0, 19, 0, y), "L"), (g, n, end, row))
            self.assertEqual(c.word((0, 19, 1, y)), 0x1170)
            for x in range(left, end + 1):
                self.assertEqual(c.word((g, n, x, row)), 0x1170)
        for x in (14, 18):
            for y in range(8):
                self.assertEqual(c.word((94, 28, x, y)), 0x1170)
        for x in range(10):
            self.assertEqual(
                c.word((91, 60, x, 0)), c.word((37, 8, 14 + x, 19)) | 0x400
            )
            self.assertEqual(c.word((91, 60, x, 1)), 0x1643)

    def journey(self, c, proof):
        # Conferir cada botão contra os metatiles da ROM e o destino recíproco.
        self.assertEqual(proof["pier"][1], ["N", 37, 8, 10, 17, True, False])
        self.assertEqual(proof["pier"][-1], ["A", 37, 8, 10, 18, True, True])
        steps = proof["steps"]
        route = "L" * 11 + "U" * 40 + "R" * 101 + "U" * 26
        buttons = route + route[::-1].translate(str.maketrans("UDLR", "DURL"))
        self.assertEqual(len(steps), len(buttons) + 1)
        pos = (0, 29, 0, 17)
        self.assertEqual(steps[0]["position"], list(pos))
        for index, key in enumerate(buttons, 1):
            pos = c.step(pos, key)
            sample = steps[index]
            self.assertEqual(
                sample["action"], {"U": "N", "D": "S", "L": "O", "R": "L"}[key]
            )
            self.assertEqual(sample["position"], list(pos))
            self.assertTrue(sample["surf"] and sample["control"] and sample["field"])
            self.assertFalse(sample["pending"])
            self.assertGreater(sample["frame"], steps[index - 1]["frame"])
        self.assertEqual(steps[len(route)]["position"], [37, 8, 7, 19])
        self.assertEqual(pos, (0, 29, 0, 17))
        for i, xy in {
            "3": [23, 66],
            "11": [21, 65],
            "35": [20, 65],
            "46": [20, 65],
        }.items():
            for zoom in (0, 1):
                self.assertEqual(
                    proof["atlas"][i][f"atlas-{zoom + 1}x"][:3], [*xy, zoom]
                )
        for name, key in {
            "porto": "D",
            "lateral": "R",
            "praia": "L",
            "estreito": "L",
            "ilha": "D",
            "curva": "D",
            "canto": "R",
        }.items():
            a, b, back = proof["final"][name]
            self.assertEqual(c.step(tuple(a), key), tuple(b))
            self.assertEqual(a, back)

    def port(self, files):
        # O miolo do casco é opaco. Comparar os mesmos pixels do barco,
        # excluindo as ondas e a placa da rota no alto da imagem.
        def hull(name, x, y):
            with Image.open(BytesIO(files.read(name + ".png"))) as im:
                return im.crop((x, y, x + 28, y + 18)).tobytes()

        expected = hull("porto-base", 160, 39)
        for name, x, y in [
            ("porto-final", 160, 39),
            ("porto-final-passo", 160, 23),
            ("lateral-final-passo", 96, 7),
            ("cais-depois", 64, 7),
            ("cais-retorno", 64, 7),
        ]:
            self.assertTrue(hull(name, x, y) == expected, name)
