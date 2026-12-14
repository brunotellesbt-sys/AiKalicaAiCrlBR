"""Offline mGBA evidence and boundary tests for the two Gen 1–4 editions."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "Aqui/ia5-camaras-e-treino/golpes/manuais"
MOD = ROOT / "mods/hoenn/gen1-4-golpes-manuais"


class ManualMovesTests(unittest.TestCase):
    def test_coast_build_trainer_move_sources(self):
        subprocess.run([sys.executable, "-BS", CHECK / "linhagem_248.py"], check=True, cwd=ROOT)

    def test_generation_pp_and_friendship(self):
        subprocess.run([sys.executable, "-BS", CHECK / "conferir_manuais.py"], check=True, cwd=ROOT)

    @unittest.skipUnless(shutil.which("cc"), "Requires a host C compiler")
    def test_roll_and_category_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "controle"
            subprocess.run(
                [
                    "cc",
                    "-std=c99",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-I",
                    MOD,
                    CHECK / "controle.c",
                    "-o",
                    binary,
                ],
                check=True,
            )
            subprocess.run([binary], check=True)


if __name__ == "__main__":
    unittest.main()
