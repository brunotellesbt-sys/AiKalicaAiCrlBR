"""Oeste da Rota 114, balsa de Cinnabar e contorno da Rota 104."""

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
    "rocha": ((96, 7, 5, 11), (96, 7, 5, 11)),
    "foz": ((96, 7, 62, 9), (96, 7, 62, 9)),
    "canal": ((96, 8, 3, 30), (96, 8, 3, 30)),
    "sul": ((92, 69, 3, 0), (92, 69, 3, 0)),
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
                self.terrain(c, Coast(base))
                self.journey(c, proof)
                self.port(files)
                self.borders(files)
                for name, (old, new) in SAVES.items():
                    verify_pair(
                        files.read(name + "-antes.sav"),
                        files.read(name + "-depois.sav"),
                        old,
                        new,
                    )

    def test_continue_primeira_versao(self):
        # Inclui as casas que a primeira versão do PR deixou navegáveis.
        expected = {
            "foz": [[96, 7, 14, 6], [96, 7, 5, 11]],
            "curva": [[96, 7, 14, 9], [96, 7, 14, 9]],
            "canal": [[96, 8, 1, 4], [96, 8, 3, 4]],
            "norte": [[92, 2, 3, 7], [92, 2, 3, 6]],
            "pedra": [[93, 93, 31, 26], [93, 93, 30, 26]],
            "recife": [[94, 16, 14, 1], [94, 16, 11, 1]],
            "ilha": [[94, 28, 15, 7], [94, 28, 13, 7]],
        }
        with ZipFile(PROOF / "primeira.zip") as files:
            for ed in ("Normal", "Hard"):
                self.assertEqual(
                    json.loads(files.read(ed + "/posicoes.json")), expected
                )
                for name, (before, after) in expected.items():
                    prefix = ed + "/" + name
                    verify_pair(
                        files.read(prefix + "-antes.sav"),
                        files.read(prefix + "-depois.sav"),
                        tuple(before),
                        tuple(after),
                    )

    def terrain(self, c, base):
        # A ligação oeste só acrescenta saídas às duas listas existentes.
        for key, extra in [((96, 7), (3, -9, 95, 67)), ((95, 67), (4, 9, 96, 7))]:
            w, h, ptr, links = base.layout(*key)
            self.assertEqual(c.layout(*key), (w, h, ptr, [*links, extra]))
        for k in [
            (0, 29),
            (0, 20),
            (94, 79),
            (92, 69),
            (0, 30),
            (92, 2),
            (93, 93),
            (94, 16),
            (94, 28),
        ]:
            w, h, ptr, _ = c.layout(*k)
            self.assertEqual(c.layout(*k), base.layout(*k))
            stop = ptr + 2 * w * h
            self.assertTrue(c.data[ptr:stop] == base.data[ptr:stop], k)
        self.assertEqual(c.layout(96, 7)[:2], (63, 32))
        self.assertEqual(c.layout(96, 8)[:2], (7, 31))
        self.assertEqual(c.layout(96, 8), base.layout(96, 8))
        expected = {(5, 30): 0x1170, (6, 30): 0x15F9}
        for y in range(31):
            for x in range(7):
                pos = (96, 8, x, y)
                self.assertEqual(c.word(pos), expected.get((x, y), base.word(pos)))
        for y in range(16, 19):
            self.assertEqual(c.step((0, 29, 0, y), "L"), (96, 7, 62, y - 8))
        for x in range(1, 5):
            self.assertEqual(c.step((96, 8, x, 30), "D"), (92, 69, x + 1, 0))
        for y in range(8, 16):
            self.assertEqual(c.step((96, 7, 0, y), "L"), (95, 67, 7, y + 9))
            for x in range(5):
                self.assertEqual(c.word((96, 7, x, y)), 0x1189 if y == 8 else 0x1170)
        for y in range(32):
            for x in range(63):
                pos = (96, 7, x, y)
                if (x, y) in ((4, 25), (15, 27), (23, 27)):
                    self.assertEqual((base.word(pos), c.word(pos)), (0x1570, 0x15F9))
                elif x >= 5 or not 8 <= y <= 22:
                    self.assertEqual(c.word(pos), base.word(pos))
                if base.word(pos) & 0xFC00 == 0x1000:
                    self.assertEqual(c.word(pos), base.word(pos))
        # Uma só linha no lado da Sea393/416. Preservar a entrada na praia.
        for y in range(45, 50):
            self.assertEqual(c.step((0, 19, 0, y), "L"), (93, 93, 31, y - 27))
        for y in range(50, 66):
            wall = (93, 93, 31, y - 27) if y < 59 else (94, 16, 23, y - 59)
            self.assertEqual(c.word(wall), 0x15F9)
            for x in (0, 1):
                self.assertEqual(c.word((0, 19, x, y)), 0x1170)
        for x in (0, 1):
            self.assertEqual(c.word((0, 19, x, 66)), 0x1170)
            self.assertEqual(c.word((0, 19, x, 67)), 0x15F9)
            self.assertEqual(c.word((0, 19, x, 44)), 0x15F9)
        # A faixa de Surf aberta em cada entrada permanece transitável.
        for key, offset, rows, coast in [
            ((0, 20), 37, range(38, 45), (94, 79)),
            ((0, 30), 31, range(32, 38), (92, 69)),
        ]:
            for y in rows:
                pos = (*key, 0, y)
                other = (*coast, 7, y - offset)
                self.assertEqual(c.step(pos, "L"), other)
                self.assertEqual(c.step(other, "R"), pos)
        for x in range(10):
            self.assertEqual(
                c.word((91, 60, x, 0)), c.word((37, 8, 14 + x, 19)) | 0x400
            )
            self.assertEqual(c.word((91, 60, x, 1)), 0x1643)

    def journey(self, c, proof):
        # Conferir cada botão contra os metatiles da ROM e o destino recíproco.
        self.assertEqual(proof["pier"][1], ["N", 37, 8, 10, 17, True, False])
        self.assertEqual(proof["pier"][-1], ["A", 37, 8, 10, 18, True, True])
        for name, length, goal, via, excluded, pins in [
            (
                "norte",
                302,
                (37, 8, 7, 19),
                [(96, 7, 5, 11), (95, 67, 7, 20)],
                (96, 8),
                {3: (23, 65), 62: (13, 65), 67: (13, 65), 68: (13, 70), 95: (13, 67)},
            ),
            (
                "sul",
                131,
                (0, 30, 5, 35),
                [(96, 8, 1, 0), (92, 69, 3, 0)],
                (95, 67),
                {85: (13, 66), 117: (16, 77)},
            ),
        ]:
            steps = proof[name]["steps"]
            self.assertEqual(len(steps), length * 2 + 1)
            start = pos = (0, 29, 0, 17)
            self.assertEqual(steps[0]["position"], list(pos))
            for i, sample in enumerate(steps[1:], 1):
                key = {"N": "U", "S": "D", "O": "L", "L": "R"}[sample["action"]]
                pos = c.step(pos, key)
                self.assertEqual(sample["position"], list(pos))
                self.assertNotEqual(pos[:2], excluded)
                self.assertTrue(
                    sample["surf"] and sample["control"] and sample["field"]
                )
                self.assertFalse(sample["pending"])
                self.assertGreater(sample["frame"], steps[i - 1]["frame"])
                if i > length:
                    self.assertEqual(
                        sample["position"], steps[length * 2 - i]["position"]
                    )
            self.assertEqual(steps[length]["position"], list(goal))
            self.assertEqual(pos, start)
            for point in via:
                self.assertIn(list(point), [s["position"] for s in steps[:length]])
            for i, xy in pins.items():
                for zoom in (0, 1):
                    self.assertEqual(
                        proof[name]["atlas"][str(i)][f"atlas-{zoom + 1}x"][:3],
                        [*xy, zoom],
                    )
        for name, key in {
            "porto": "D",
            "lateral": "R",
            "praia": "L",
            "estreito": "D",
            "oeste": "L",
            "margem": "D",
            "ilha": "D",
            "curva": "D",
            "canto": "D",
            "divisa105": "D",
            "entrada105": "L",
            "canal114": "D",
            "entrada115": "L",
        }.items():
            a, b, back = proof["final"][name]
            self.assertEqual(c.step(tuple(a), key), tuple(b))
            self.assertEqual(a, back)

    def borders(self, files):
        # A água animada muda entre quadros. Ler só os pixels opacos da
        # pedra e usar a fileira física da 104 como referência de cor.
        def sample(im, x, y):
            return tuple(
                im.getpixel((16 * x + dx, 16 * y + dy))
                for dx, dy in ((8, -2), (6, -1), (4, 1), (7, 2), (10, 2), (8, 3))
            )

        with Image.open(BytesIO(files.read("quina104-final.png"))) as im:
            stone = sample(im, 7, 9)
        for name, column, rows, turns in [
            ("acesso104", 6, range(1, 6), [(4, 5), (5, 5)]),
            ("quina104", 5, range(1, 8), [(6, 7), (7, 7), (7, 8)]),
            ("alto105", 4, range(1, 10), [(5, 1), (6, 1), (7, 1), (5, 9)]),
            ("baixo105", 4, range(1, 7), [(5, 6), (6, 6)]),
            ("curva114", 5, range(6, 10), [(4, 6), (11, 6), (12, 6)]),
            ("canal114", 10, range(1, 7), [(9, 6)]),
            ("margem115", 6, range(3, 10), [(5, 3)]),
            ("baixo115", 6, range(1, 10), []),
            ("canto115", 7, range(6, 10), [(6, 6)]),
        ]:
            with Image.open(BytesIO(files.read(name + "-final.png"))) as im:
                for x, y in [(column, y) for y in rows] + turns:
                    self.assertEqual(sample(im, x, y), stone, (name, x, y))
                if name in ("alto105", "baixo115", "quina104"):
                    for y in range(2, 7):
                        for x in (column - 1, column + 1):
                            self.assertNotEqual(sample(im, x, y), stone, (name, x, y))

        # Após cruzar para a Coast14, a coluna 6 já é desenhada pela
        # Sea473. A coluna 7 deve ter água acima da pedra da esquina.
        with Image.open(BytesIO(files.read("entrada105-final-passo.png"))) as im:
            self.assertEqual(sample(im, 6, 1), stone)
            self.assertNotEqual(sample(im, 7, 1), stone)
            self.assertEqual(sample(im, 7, 2), stone)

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
