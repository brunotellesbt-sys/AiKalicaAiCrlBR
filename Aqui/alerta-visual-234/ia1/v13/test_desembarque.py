"""Confere as baterias, os percursos e os controles da Silph sem chamar o emulador."""
from hashlib import sha256
import json
from pathlib import Path
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SILPH = json.loads((ROOT / "mods/hoenn/gen1-4-ocupacao-silph/manifest.json").read_bytes())


class TestDesembarque(unittest.TestCase):
    def setUp(self):
        self.saves = self.enterContext(ZipFile(HERE / "legado-agua.zip"))
        self.logs = self.enterContext(ZipFile(HERE / "retorno-agua.zip"))

    def test_baterias(self):
        self.assertIsNone(self.saves.testzip())
        self.assertIsNone(self.logs.testzip())
        self.assertEqual(sum(f.endswith(".sav") for f in self.saves.namelist()), 24)
        for ed in ("Normal", "Hard"):
            for place in ("17-8", "20-19"):
                for mode in ("pe", "surf"):
                    stem = f"{place}-{mode}"
                    meta = json.loads(self.saves.read(f"{ed}/{stem}.json"))
                    self.assertEqual(meta["rom"], SILPH[ed]["parent_sha256"])
                    for version in ("v12", "v13", "terra"):
                        battery = self.saves.read(f"{ed}/{version}-{stem}.sav")
                        self.assertEqual(len(battery), 131072)
                        self.assertEqual(sha256(battery).hexdigest(), meta[version])
                    for image in meta.get("imagens", []):
                        pixels = self.saves.read(f"{ed}/" + image["arquivo"])
                        self.assertEqual(sha256(pixels).hexdigest(), image["sha256"])

    def test_dois_sentidos(self):
        for ed in ("Normal", "Hard"):
            for version, field in (("233", "parent_sha256"), ("245", "rom_sha256")):
                prefix = f"{version}/{ed}"
                log = json.loads(self.logs.read(f"{prefix}/desembarque.json"))
                self.assertEqual(log["rom"], SILPH[ed][field])
                self.assertTrue(log["reproduzir"])
                self.assertEqual(len(log["casos"]), 12)
                self.assertEqual(len({row["arquivo"] for row in log["casos"]}), 12)
                for row in log["casos"]:
                    name = row["arquivo"]
                    save = self.saves.read(f"{ed}/{name}")
                    self.assertEqual(sha256(save).hexdigest(), row["sha256"])
                    start, sx, sy, mode = Path(name).stem.split("-")
                    x, y = int(sx) - 2, int(sy)
                    active = mode == "surf"
                    expected = []
                    if start != "terra":
                        expected.extend([[x + 2, y, active], [x + 1, y, active],
                                         [x, y, active], [x, y + 1, active]])
                        self.assertIn("grama", row)
                    expected.append([x, y + 1, active])
                    if active:
                        expected.extend([[x, y, True], [x + 1, y, True], [x + 1, y - 1, True],
                                         [x, y - 1, False], [x, y - 1, False]])
                        self.assertIn("recuperacao", row)
                    expected.extend([[x, y, False], [x, y + 1, False]])
                    self.assertEqual(row["percurso"], expected)
                    if start == "terra" and active:
                        frame = row["quadro"]
                        pixels = self.logs.read(f"{prefix}/" + frame["arquivo"])
                        self.assertEqual(sha256(pixels).hexdigest(), frame["sha256"])

    def test_silph_e_portos(self):
        for ed, info in SILPH.items():
            def load(name):
                return json.loads(self.logs.read(f"245/{ed}/{name}.json"))

            cases = load("fases")
            self.assertEqual(cases["rom"], info["rom_sha256"])
            self.assertEqual(len(cases["fases"]), 9)
            for name, phase in cases["fases"].items():
                before = phase["antes"]
                self.assertEqual(before, phase["apos_continue"])
                self.assertTrue(before["coerente"])
                self.assertEqual(bool(before["rockets_na_camera"]),
                                 name in {"seis", "seis-outra-ordem"})
            entries = load("entrada")
            self.assertEqual(len(entries), 12)
            self.assertTrue(all(e["rom"] == info["rom_sha256"] for e in entries))
            ports = load("portos")
            self.assertEqual(ports["rom"], info["rom_sha256"])
            self.assertEqual({r["porto"] for r in ports["portos"]},
                             {"16-lavender", "16-one", "16-vermilion", "16-slateport"})


if __name__ == "__main__":
    unittest.main()
