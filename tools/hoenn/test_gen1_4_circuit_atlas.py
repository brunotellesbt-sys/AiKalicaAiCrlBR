"""A vila tem identidade própria sem substituir a Rota 25, Cerulean ou a balsa."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
import unittest
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-circuit-atlas"
layer = run_path(str(MOD / "montar.py"))
atlas = layer["atlas"]
encode = layer["encode"]


class CircuitTown(unittest.TestCase):
    def test_roms(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                game = rom_at_layer(ROOT, ed, MOD.name)
                base = layer["parent"](game, ed)
                self.assertEqual(layer["install"](base, ed), game)
                self.assertEqual(len(game), 32 * 1024 * 1024)
                for pos in (0x17AA24, 0x17AEEC, 0x17AF60):
                    self.assertEqual(unpack_from("<I", game, pos)[0], 1225)
                for index, expected in (
                    (68, (0x2503, 91, 76, 14, 0x08412EDE)),
                    (107, (0x252C, 125, 79, 6, 0x0841320F)),
                    (1224, (0x3E00, 125, 83, 6, 0x08451CEF)),
                ):
                    self.assertEqual(unpack_from("<HHBBxxI", game, 0x4E24C8 + 12 * index), expected)
                for pos, name in ((0x412EDE, "CERULEAN CITY"), (0x41320F, "ROUTE 25"),
                                  (0x34C863, "SEA COTTAGE|BILL lives here!"), (0x451CEF, "CIRCUIT TOWN")):
                    self.assertTrue(game.startswith(encode(name) + b"\xff", pos))
                self.assertEqual(game.count(encode("CERULEAN PORT")), 0)
                # 27 referências existentes, o novo ponto e a janela de SAVE.
                self.assertEqual(game.count(pack("<I", 0x08451CEF)), 29)
                # Os destinos antigos mantêm a ordem, o código da viagem e o desembarque.
                for start, end in ((0x34C3C5, 0x34C3CE), (0x1549000, 0x154B000),
                                   (0x3E22E6, 0x3E5303), (0x4E6900, 0x4E6B00), (0x108A344, 0x108B060)):
                    self.assertEqual(game[start:end], base[start:end])
                for scale in (1, 2):
                    pixels = atlas.read(base, scale)
                    for y in range(4 * scale, 9 * scale):
                        for x in range(81 * scale, 86 * scale):
                            inner = 82 <= x // scale <= 84 and 5 <= y // scale <= 7
                            pixels[y * 224 * scale + x] = 9 if inner else 15
                    self.assertTrue(pixels == atlas.read(game, scale))

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(ROOT / f"Aqui/b2-circuit-town/{ed}.zip") as z:
                record = json.loads(z.read("campo.json"))
                before, after = record["antes"], record["depois"]
                meta = json.loads((MOD / "manifest.json").read_bytes())[ed]
                self.assertEqual(before["sha256"], meta["parent_sha256"])
                self.assertEqual(after["sha256"], meta["rom_sha256"])
                self.assertEqual(sha256(z.read("leste-antes.sav")).hexdigest(), before["leste-bateria"])
                for side, x in (("oeste", 42), ("leste", 43)):
                    self.assertEqual(before[side][-1], 255)
                    self.assertEqual(after[side][:3], [[37, 44], [x, 8], True])
                    self.assertNotEqual(after[side][-1], 255)
                    self.assertEqual(after[side + "-continue"][:3], after[side][:3])
                self.assertEqual(z.read("oeste-save-antes.png"), z.read("oeste-save-depois.png"))
                self.assertNotEqual(z.read("leste-save-antes.png"), z.read("leste-save-depois.png"))
                for zoom in (0, 1):
                    suffix = f"-{zoom + 1}x"
                    for tag in ("leste", "casa", "porto", "volta", "antiga"):
                        self.assertEqual(after[tag + "-atlas" + suffix], [1224, 1224, 83, 6, 83, 6, zoom])
                    self.assertEqual(after["leste-cursor" + suffix], [1224, 107, 80, 6, 83, 6, zoom])
                    self.assertEqual(after["oeste-cursor" + suffix], [107, 1224, 83, 6, 80, 6, zoom])
                    for side in ("leste", "oeste"):
                        self.assertEqual(after[side + "-select" + suffix], after[side + "-atlas" + suffix])
                for leg, port in (("ida", 41), ("volta", 48)):
                    self.assertGreaterEqual(after[leg + "-animacao"], 5)
                    self.assertEqual(after[leg + "-chegada"][:3], [[76, port], [16, 13], True])
                for tag, xy in (("saida-casa", [51, 5]), ("saida-porto", [64, 10]), ("volta-cais", [64, 10])):
                    self.assertEqual(after[tag][:3], [[37, 44], xy, True])
                    self.assertNotEqual(after[tag][-1], 255)
