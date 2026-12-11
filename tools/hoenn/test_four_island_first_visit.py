"""Protect the west-edge first visit and the land path on both Gen 1–4 ROMs."""

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]


class FourIslandFirstVisit(unittest.TestCase):
    def test_coast_regression_and_recorded_native_saves(self):
        verifier = ROOT / "Aqui/provas-ia2-gen1-4/acessos-dirigidos/provas.py"
        subprocess.run([sys.executable, str(verifier)], check=True)


if __name__ == "__main__":
    unittest.main()
