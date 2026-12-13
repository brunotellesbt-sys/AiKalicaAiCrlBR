"""Regressions for the two Gen 1–4 builds, independent of locally installed ROMs."""

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "Aqui/ia5-camaras-e-treino/golpes/torneio/conferir_torneio.py"


class InitialMovesTests(unittest.TestCase):
    def test_merged_campaign_and_saved_games(self):
        check = ROOT / "Aqui/integracao-ia1-pos-221/conferir.py"
        subprocess.run([sys.executable, "-B", check], check=True, cwd=ROOT)

    def test_native_party_and_battery_evidence(self):
        subprocess.run([sys.executable, "-S", CHECK], check=True, cwd=ROOT)


if __name__ == "__main__":
    unittest.main()
