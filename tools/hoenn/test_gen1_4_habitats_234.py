"""Gen 1–4 encounter control for the maps listed in #234."""

from pathlib import Path
import subprocess
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "Aqui/ia5-camaras-e-treino/habitats-234/regressao.py"


class HabitatAlertTests(unittest.TestCase):
    def test_original_frames(self):
        gallery = ROOT / "docs/design/habitats-234"
        with ZipFile(CHECK.parent / "provas.zip") as archive:
            for name in (
                "Normal-12-terra-inicio",
                "Hard-114-queda-continue",
                "Normal-Pallet-volta",
                "Hard-Cinnabar-leste",
            ):
                edition, frame = name.split("-", 1)
                with self.subTest(name=name):
                    expected = archive.read(f"{edition}/campo/{frame}.png")
                    self.assertEqual((gallery / f"{name}.png").read_bytes(), expected)

    def test_area_encounters_and_continue(self):
        subprocess.run([sys.executable, "-BS", CHECK], check=True, cwd=ROOT)


if __name__ == "__main__":
    unittest.main()
