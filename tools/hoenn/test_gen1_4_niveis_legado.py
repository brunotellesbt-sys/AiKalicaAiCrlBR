"""Regression checks for historical moves and battle controls in Gen 1–4."""

import json
from pathlib import Path
from runpy import run_path
import struct
import subprocess
import sys
import unittest

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-niveis-legado"
CHECK = ROOT / "Aqui/ia5-camaras-e-treino/golpes/legado/conferir_legado.py"
PACK = run_path(str(MOD / "montar.py"))


class LegacyMoves(unittest.TestCase):
    def test_evidence(self):
        subprocess.run([sys.executable, "-BS", CHECK], check=True, cwd=ROOT)

    def test_selector_and_round_trip(self):
        hook, start, end = (PACK[k] for k in ("HOOK", "START", "END"))
        nicolas = run_path(str(MOD.parent / "gen1-4-nicolas/montar.py"))
        previous = nicolas["pointer"](nicolas["START"])
        self.assertEqual(hook, nicolas["HOOK"])
        self.assertEqual(json.loads((MOD / "manifest.json").read_bytes())["arquivos"], [])
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
                parent = PACK["parent"](data, ed)
                self.assertEqual(PACK["install"](parent, ed), data)
                self.assertEqual(parent[hook:hook+4], previous)
                self.assertEqual(data[hook:hook+4], struct.pack("<I", start + 0x08000001))
                # A última instrução do novo ponto de entrada retoma Nicolas.
                self.assertEqual(data[start+10:start+20], b"\x01\x4b\x18\x47\x00\x00" + previous)
                self.assertEqual(data[:hook], parent[:hook])
                self.assertEqual(data[hook+4:start], parent[hook+4:start])
                self.assertEqual(data[end:], parent[end:])
                self.assertEqual(PACK["patch"](parent, data[start:end]), data)
                with self.assertRaises(ValueError):
                    PACK["patch"](data, data[start:end])


if __name__ == "__main__":
    unittest.main()
