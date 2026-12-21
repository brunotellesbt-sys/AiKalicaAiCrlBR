"""Vincular os percursos e as 44 lutas à versão em que foram conferidos."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack
import sys
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign

PROOF = ROOT / "Aqui/l2-moradias"
LAYER = "gen1-4-telhados"
L1 = ROOT / "mods/hoenn/gen1-4-moradias"
audit = run_path(str(PROOF / "inventario.py"))


class MoradiasL2(TestCase):
    def test_fronts(self):
        data = json.loads((PROOF / "inventario.json").read_bytes())
        audit["validate"](data)
        self.assertEqual(sum(len(t["portas"]) for t in data), 63)
        self.assertEqual(sum(bool(t["lider"]) for t in data), 15)
        self.assertEqual((PROOF / "FACHADAS.md").read_text(), audit["table"](data))
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                game = Campaign(rom_at_layer(ROOT, ed, LAYER))
                maps = [game.map(k) for k in game.ids]
                grids = {}
                for key, mid in game.ids.items():
                    lid = game.lids[key]
                    if mid == "MAP_FUCHSIA_CITY_HOUSE2":
                        label = "fundos"
                    elif lid in {t["grade"] for t in data}:
                        label = lid
                    else:
                        continue
                    layout, raw, *_ = game.layout(lid)
                    grids[label] = list(iter_unpack("<%dH" % layout["width"], raw))
                self.assertEqual(audit["inspect"](maps, grids), data)

    def test_home_rematches(self):
        homes = json.loads((L1 / "enderecos.json").read_bytes())
        manifest = json.loads(
            (ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes()
        )
        expected = [i for i in range(24) if i not in (6, 11)]
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / (ed + ".zip")) as z:
                proof = json.loads(z.read("resultado.json"))
                self.assertEqual(proof["rom"], manifest[ed]["rom_sha256"])
                self.assertEqual([x["indice"] for x in proof["casos"]], expected)
                for row in proof["casos"]:
                    i = row["indice"]
                    h = homes[i]
                    self.assertEqual(
                        (row["lider"], row["casa"], row["oponente"]),
                        (h["name"], h["home"], h["opponent"]),
                    )
                    self.assertEqual(row["resultado"], 1)
                    self.assertTrue(row["convite_repetido"])
                    self.assertEqual(len(row["insignias_antes"]), 24)
                    self.assertEqual(row["insignias_antes"], row["insignias_depois"])
                    data = z.read(f"{i:02}.sav")
                    self.assertEqual(len(data), 131072)
                    self.assertEqual(sha256(data).hexdigest(), row["save"])
                    for name in (
                        "entrada",
                        "convite",
                        "luta",
                        "volta",
                        "continue",
                        "novo",
                    ):
                        self.assertTrue(
                            z.read(f"{i:02}-{name}.png").startswith(b"\x89PNG")
                        )
