"""Proteger a continuidade da mata na Rota 106 e na câmera de Dewford."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into
import unittest
from zipfile import ZipFile

from PIL import Image

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-mata-dewford"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer


class DewfordWoods(unittest.TestCase):
    def test_layout_and_view(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                parent = build["parent"](rom, ed)
                self.assertEqual(build["install"](parent, ed), rom)
                base = Campaign(parent)
                expected = bytearray(parent)
                pos = pointer(parent, base.layouts[22] + 12) + 2 * (80 * 19 + 59)
                self.assertEqual(int.from_bytes(parent[pos : pos + 2], "little"), 0x1570)
                pack_into("<H", expected, pos, 0x0639)
                for site in build["SITES"]:
                    expected[site : site + 4] = build["common"]["call"](build["START"], site)
                start, end = build["START"], build["END"]
                expected[start:end] = rom[start:end]
                self.assertEqual(sha256(expected).digest(), sha256(rom).digest())

                with ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                    log = json.loads(z.read("teste.json"))
                    self.assertEqual(log["antes"]["sha256"], sha256(parent).hexdigest())
                    self.assertEqual(log["depois"]["sha256"], sha256(rom).hexdigest())
                    states = log["depois"]["campo"]
                    self.assertEqual(states["limite"], [0, 21, 47, 18])
                    self.assertEqual(states["entrada"][:2], [24, 7])
                    self.assertEqual(states["saida"], [0, 21, 48, 17])
                    self.assertEqual(states["save-anterior"], [0, 11, 4, 0])
                    self.assertEqual(states["retorno"], [0, 21, 64, 19])

                    def block(scene, x, y):
                        with Image.open(BytesIO(z.read(f"{scene}-depois.png"))) as image:
                            return image.crop((x, y, x + 16, y + 16)).tobytes()

                    # Mesmo desenho da mata da cidade após a travessia e o Continue.
                    tree = block("cidade", 8, 120)
                    for scene in ("casa", "volta", "continue", "save-anterior", "retorno"):
                        self.assertEqual(block(scene, 8, 120), tree)
                    for scene in ("caverna", "mata"):
                        for x in range(8, 224, 16):
                            self.assertEqual(block(scene, x, 120), tree)
                    self.assertEqual(block("encosta", 152, 104), block("encosta", 152, 120))


if __name__ == "__main__":
    unittest.main()
