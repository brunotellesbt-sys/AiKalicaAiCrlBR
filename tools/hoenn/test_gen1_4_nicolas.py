"""Regression tests for the level boundary on the second member of trainer 3358."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
import unittest

from gen1_4_downloads import CURRENT, rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-nicolas"
QA = ROOT / "Aqui/ia5-camaras-e-treino/golpes/nicolas"
PATCH = run_path(str(PACK / "montar.py"))
ROWS = json.loads((PACK / "manifest.json").read_bytes())


class Nicolas(unittest.TestCase):
    def test_records(self):
        subprocess.run([sys.executable, "-BS", QA / "conferir_nicolas.py"], check=True, cwd=ROOT)

    def test_coast_saves(self):
        habitat = QA.parents[1] / "habitats-234"
        archive = habitat / "costa-nicolas.zip"
        self.assertEqual(
            sha256(archive.read_bytes()).hexdigest(),
            "3857b01b01fd17d18c3a0b730ff577db2e821b02990781185b3481579efee4bf",
        )
        subprocess.run(
            [
                sys.executable,
                "-BS",
                habitat / "conferir_costa.py",
                "--arquivo",
                archive,
                "--manifesto",
                PACK / "manifest.json",
            ],
            check=True,
            cwd=ROOT,
        )

    def test_patch_scope(self):
        parent = json.loads(PATCH["PARENT"].read_bytes())
        for ed, row in ROWS.items():
            self.assertEqual(row["parent_sha256"], parent[ed]["rom_sha256"])
            self.assertEqual(sha256((PACK / f"{ed}.bps").read_bytes()).hexdigest(), row["bps_sha256"])
            # Último par em que o salto entra diretamente no filtro de Nicolas.
            raw = rom_at_layer(ROOT, ed, "gen1-4-itens-galactic")
            start, hook = PATCH["START"], PATCH["HOOK"]
            code = raw[start : start + row["code_size"]]
            self.assertEqual(sha256(code).hexdigest(), row["code_sha256"])
            self.assertEqual(raw[hook : hook + 4], PATCH["pointer"](start))
            if ROOT / CURRENT != PACK / "manifest.json":
                continue
            source = PATCH["parent"](raw, ed)
            self.assertEqual(PATCH["install"](source, ed), raw)
            with self.assertRaises(ValueError):
                PATCH["install"](raw, ed)
            for offset in (hook, PATCH["PREVIOUS"], start, PATCH["TEAM"] + 8, 0x543808 + 36 + 18):
                bad = bytearray(source)
                bad[offset] ^= 1
                with self.subTest(ed=ed, offset=offset), self.assertRaises(ValueError):
                    PATCH["transform"](bad, code, ed)


if __name__ == "__main__":
    unittest.main()
