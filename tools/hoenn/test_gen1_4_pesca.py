"""Conferir os bytes das três varas e as medições dos downloads no mGBA."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-pesca"
build = run_path(str(MOD / "montar.py"))


class Pesca(TestCase):
    def test_patch(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = rom_at_layer(ROOT, ed, "gen1-4-retorno-mirage")
                expected = bytearray(base)
                for offset, before in ((0x153088, 30), (0x1530C4, 36), (0x1530C6, 33)):
                    self.assertEqual(base[offset], before)
                    expected[offset] = 121
                self.assertEqual(base[0x1530BC:0x1530BE], b"\x0a\x23")
                expected[0x1530BC] = 11
                self.assertTrue(expected == rom)
                self.assertTrue(build["adjust"](base) == rom)
                self.assertTrue(build["install"](base, ed) == rom)
                self.assertTrue(build["parent"](rom, ed) == base)
                with self.assertRaises(ValueError):
                    build["adjust"](rom)

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(MOD / "provas" / (ed + ".zip")) as z:
                proof = json.loads(z.read("medidas.json"))
                for tag, layer in (("parent", "gen1-4-retorno-mirage"), ("rom", MOD.name)):
                    self.assertEqual(proof[tag]["sha256"], sha256(rom_at_layer(ROOT, ed, layer)).hexdigest())
                    for case, record in proof[tag].items():
                        if case != "sha256":
                            for frame, digest in record["imagens"].items():
                                png = z.read(f"{tag}/{case}/{frame}.png")
                                self.assertEqual(sha256(png).hexdigest(), digest)
                for rod in (709, 710, 711):
                    for delay in (0, 1, 60, 119):
                        record = proof["rom"][f"{rod}-{delay}"]
                        self.assertGreater(record["especie"], 0)
                        steps = record["etapas"]
                        self.assertIn([record["mordida"] + delay + 1, 11], steps)
                        self.assertEqual([s for _, s in steps].count(7), 1)
                    late = proof["rom"][f"{rod}-120"]
                    self.assertIn([late["mordida"] + 121, 14], late["etapas"])
                    self.assertNotIn("especie", late)
                    self.assertNotIn("especie", proof["parent"][f"{rod}-60"])
                old = proof["parent"]["711-16"]
                self.assertEqual([s for _, s in old["etapas"]].count(7), 2)
                self.assertGreater(proof["rom"]["711-16"]["especie"], 0)
                save = z.read("rom/711-60/captura.sav")
                self.assertEqual(sha256(save).hexdigest(), proof["rom"]["711-60"]["save"])
