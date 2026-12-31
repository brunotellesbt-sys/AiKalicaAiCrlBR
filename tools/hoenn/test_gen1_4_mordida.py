"""Reproduz os patches e confere as provas de pesca e evolução em ambas as ROMs."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase, main
from zipfile import ZipFile

from evolucoes_385 import HELD, TRADES
from gen1_4_downloads import rom_at_layer
from test_gen1_4_evolucoes_385 import verify_methods

ROOT = Path(__file__).resolve().parents[2]
LAYER = "gen1-4-mordida"
MOD = ROOT / "mods/hoenn" / LAYER


class Mordida(TestCase):
    def test_patch_and_methods(self):
        patch = run_path(str(MOD / "montar.py"))
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER)
                parent = patch["parent"](rom, ed)
                self.assertEqual(rom, patch["adjust"](parent))
                self.assertEqual(rom, patch["install"](parent, ed))
                self.assertEqual(rom[0x3F0549:0x3F0550], bytes.fromhex("6a5a0575053f08"))
                self.assertEqual(rom[0x3F0575:0x3F05AF], parent[0x3F0575:0x3F05AF])
                self.assertEqual(rom[0x17959C:0x1795A0], bytes.fromhex("01207047"))
                verify_methods(rom)

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            meta = json.loads((MOD / "manifest.json").read_bytes())[ed]
            with self.subTest(edition=ed), ZipFile(ROOT / "Aqui/mordida" / (ed + ".zip")) as z:
                report = json.loads(z.read("resumo.json"))
                for phase, key in (("antes", "parent"), ("depois", "rom")):
                    row = report[phase]
                    self.assertEqual(row["rom"], meta[key + "_sha256"])
                    for name, digest in row["imagens"].items():
                        self.assertEqual(sha256(z.read(f"{phase}/{name}.png")).hexdigest(), digest)
                    for rod in ("709", "710", "711"):
                        casts = row[rod]
                        self.assertEqual([c["frame"] for c in casts],
                                         [c["frame"] for c in report["antes"][rod]])
                        self.assertEqual(["especie" in c for c in casts], [False, False, phase == "depois"])
                        self.assertIn(rod + "-3", row["imagens"])
                for name in ("oak", "birch", "709-3", "710-3", "711-3"):
                    self.assertNotEqual(report["antes"]["imagens"][name], report["depois"]["imagens"][name])
                new = report["depois"]
                self.assertEqual(new["piso"], [[35, 34, 241], [34, 34, 0], [35, 34, 241],
                                               [35, 34, 242], [100, 100, 0], [35, 34, 241]])
                for rod in ("709", "710", "711", "mista"):
                    self.assertEqual([r["var"] for r in new[rod]], [241, 242, 0])
                    self.assertGreater(new[rod][2]["especie"], 0)
                self.assertEqual(sha256(z.read("depois/duas.sav")).hexdigest(), new["mista"][1]["save"])
                evolutions = new["destinos"]
                self.assertEqual(evolutions["regiao"], {str(i): 1 for i in (0, 1, 2, 3, 241, 242)})
                self.assertEqual(evolutions["destinos"], {"25": 26, "102": 103, "104": 105,
                                                         "109": 110, "439": 122, "156": 157})
                for name, (_, target) in TRADES.items():
                    self.assertEqual(evolutions["trocas"][name], [0, target])
                for name, (_, target, _) in HELD.items():
                    self.assertEqual(evolutions["trocas"][name], [0, 0, target])


if __name__ == "__main__":
    main()
