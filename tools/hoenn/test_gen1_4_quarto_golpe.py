"""Regressão do quarto golpe nas edições Gen 1–4."""

from pathlib import Path
from runpy import run_path
import struct
import subprocess
import sys
import unittest

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-quarto-golpe"
CHECK = ROOT / "Aqui/ia5-camaras-e-treino/golpes/quarto/conferir_quarto.py"
PACK = run_path(str(MOD / "montar.py"))


class FourthSlot(unittest.TestCase):
    def test_mgba(self):
        subprocess.run([sys.executable, "-BS", CHECK], check=True, cwd=ROOT)

    def test_scope(self):
        hook, start, end = (PACK[key] for key in ("HOOK", "START", "END"))
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                old = PACK["parent"](rom, ed)
                self.assertEqual(PACK["install"](old, ed), rom)
                self.assertEqual(PACK["patch"](old, rom[start:end]), rom)
                self.assertEqual(rom[hook:hook+4], struct.pack("<I", 0x08000001 + start))
                self.assertEqual(rom[start+16:start+20], old[hook:hook+4])
                self.assertEqual(len(PACK["rules"](old)), 7)
                with self.assertRaises(ValueError):
                    PACK["patch"](rom, rom[start:end])


if __name__ == "__main__":
    unittest.main()
