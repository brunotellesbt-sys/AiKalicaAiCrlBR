"""Case 16. Retain the pre-fix saves and the observations from the new pair."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import unittest
from zipfile import ZipFile

from gen1_4_downloads import CURRENT

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-rival-torre"
QA = ROOT / "Aqui/ia6-kanto/torre-four"
PATCH = run_path(str(PACK / "montar.py"))
RELEASE = json.loads((PACK / "manifest.json").read_bytes())
POINTERS = {0x150AFA8: 0x337416, 0x150BB94: 0x345073, 0x12B8CBC: 0x337420, 0x12B8CCC: 0x33742C}
SCENES = {
    "rustboro",
    "lavaridge",
    "route119",
    "cerulean",
    "tower",
    "route22",
    "silph",
    "pallet",
    "route107",
    "route19",
    "four",
}


class TowerIsland(unittest.TestCase):
    def test_only_four_links_and_scripts(self):
        for ed, row in RELEASE.items():
            self.assertEqual(
                sha256((PACK / f"{ed}.bps").read_bytes()).hexdigest(), row["bps_sha256"]
            )
            release = ROOT / CURRENT
            nicolas = PACK.parent / "gen1-4-nicolas/manifest.json"
            if release not in (PACK / "manifest.json", nicolas):
                continue
            data = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            if release == nicolas:
                data = run_path(str(nicolas.with_name("montar.py")))["parent"](data, ed)
            base = bytearray(data)
            start, limit = PATCH["START"], PATCH["LIMIT"]
            base[start:limit] = bytes(limit - start)
            for off, addr in POINTERS.items():
                self.assertTrue(start <= PATCH["pointer"](data, off) < limit)
                base[off : off + 4] = PATCH["address"](addr)
            self.assertEqual(PATCH["sha"](base), row["parent_sha256"])
            self.assertEqual(PATCH["install"](bytes(base), ed), data)
            with self.assertRaises(ValueError):
                PATCH["install"](data, ed)

    def steps(self, z, folder, sha):
        report = json.loads(z.read(folder + "/resultado.json"))
        self.assertEqual(report["rom"], sha)
        self.assertTrue(report["controles"])
        for row in report["etapas"]:
            if "screen" in row:
                self.assertTrue(
                    z.read(folder + "/" + row["screen"]["arquivo"]).startswith(b"\x89PNG")
                )
        return {r["name"]: r for r in report["etapas"] if "name" in r}, report

    def test_tower_approaches(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertTrue(all(f.endswith((".png", ".json")) for f in z.namelist()))
                self.assertEqual(
                    z.read("torre-leste/mapa-35-89.png"), z.read("torre-sul/mapa-35-89.png")
                )
                for side, xy in [("leste", [17, 5]), ("sul", [16, 6])]:
                    prior = side == "leste"
                    steps, report = self.steps(
                        z, "torre-" + side, row["parent_sha256" if prior else "rom_sha256"]
                    )
                    self.assertEqual("1" in steps["antes"]["actors"], prior)
                    if prior:
                        self.assertEqual(steps["atualizado"]["candidate"], row["rom_sha256"])
                        self.assertNotIn("1", steps["atualizado"]["actors"])
                    self.assertEqual(steps["passagem"]["screen"]["xy"], [16, 5])
                    self.assertNotIn("1", steps["passagem"]["actors"])
                    self.assertEqual(steps["encontro"]["actors"]["1"], [16, 5])
                    self.assertEqual(steps["encontro"]["screen"]["xy"], xy)
                    self.assertEqual(
                        [
                            (s["treinador"], s["resultado"])
                            for s in report["etapas"]
                            if "duelo" in s
                        ],
                        [(1185, 1)] if prior else [(1185, 2), (1185, 1)],
                    )
                    if not prior:
                        self.assertEqual(steps["derrota-saida"]["torre"], 0)
                    self.assertTrue(steps["vitoria-continue"]["save"])
                    self.assertEqual(steps["descida"]["screen"]["grupo_numero"], [35, 88])
                    self.assertEqual(steps["rua"]["screen"]["grupo_numero"], [37, 4])
                    self.assertEqual(steps["revisita"]["torre"], 1)
                    self.assertTrue(steps["revisita"]["free"])
                    self.assertNotIn("1", steps["revisita"]["actors"])

    def test_island_batteries_and_routes(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                for route, xy in [("porto", [4, 34]), ("casa", [24, 15]), ("surf", [0, 35])]:
                    old, _ = self.steps(z, "legado-" + route, row["parent_sha256"])
                    new, _ = self.steps(z, "atual-" + route, row["rom_sha256"])
                    self.assertEqual(old["praia"]["actors"]["10"], [8, 25])
                    self.assertFalse(old["praia"]["ocultos"][1])
                    self.assertEqual(old["atualizado"]["candidate"], row["rom_sha256"])
                    self.assertNotIn("10", old["atualizado"]["actors"])
                    self.assertTrue(new["continue"]["save"])
                    self.assertEqual(
                        new["volta"]["screen"]["grupo_numero"],
                        new["partida"]["screen"]["grupo_numero"],
                    )
                    self.assertEqual(new["reentrada"]["screen"]["grupo_numero"], [37, 15])
                    self.assertTrue(new["reentrada"]["free"])
                    self.assertEqual(new["reentrada"]["ilha"], 1)
                    if route == "surf":
                        self.assertTrue(
                            all(new[k]["surf"] for k in ("despedida", "volta", "reentrada"))
                        )
                    for s in (new, old):
                        self.assertEqual(s["fala"]["ilha"], 0)
                        self.assertEqual(s["despedida"]["ilha"], 1)
                        self.assertEqual(s["despedida"]["screen"]["xy"], xy)
                        self.assertEqual(s["passagem"]["screen"]["xy"], [8, 25])
                        self.assertTrue(s["passagem"]["free"])
                        self.assertNotIn("10", s["passagem"]["actors"])
                        self.assertTrue(s["passagem"]["ocultos"][1])

    def test_silph_access_and_occupants(self):
        conflicts = run_path(str(QA.parent / "chamada-portos/ocupacao.py"))["conflicts"]
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                scenarios = json.loads(z.read("silph/fases.json"))
                self.assertEqual(scenarios["rom"], row["rom_sha256"])
                self.assertEqual(len(scenarios["fases"]), 9)
                for name, phases in scenarios["fases"].items():
                    self.assertEqual(phases["antes"], phases["apos_continue"])
                    occupied = name in ("seis", "seis-outra-ordem")
                    self.assertEqual(bool(phases["antes"]["rockets_na_camera"]), occupied)
                    self.assertNotEqual(bool(phases["antes"]["civis_na_camera"]), occupied)
                approaches = json.loads(z.read("silph/entrada.json"))
                self.assertEqual({r["rom"] for r in approaches}, {row["rom_sha256"]})
                self.assertEqual(list(conflicts(approaches)), [])
                for approach in approaches:
                    self.assertEqual(approach["loc"], [35, 47])
                    self.assertTrue(approach["free"])

    def test_water_path(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                old = json.loads(z.read("agua/legado.json"))
                current = json.loads(z.read("agua/retomadas.json"))
                self.assertEqual(current["failures"], 0)
                self.assertEqual(current["editions"][ed]["rom"], row["rom_sha256"])
                self.assertEqual(len(current["editions"][ed]["cases"]), 18)
                self.assertEqual(old["rom"], row["rom_sha256"])
                self.assertEqual(len(old["legado"]), 12)
                self.assertEqual(len(old["perfis"]), 8)

    def test_same_progress_across_locations(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                for home in ("02", "18"):
                    for hero in (2, 1, 3, 4):
                        folder = f"perfis/{home}-{hero}"
                        port = json.loads(z.read(folder + "/record.json"))
                        self.assertEqual(
                            (port["edition"], port["home"], port["hero"]), (ed, home, hero)
                        )
                        self.assertEqual(port["rom"], row["rom_sha256"])
                        self.assertEqual(port["state"]["insignias"], [0, 0, 0])
                        self.assertEqual(
                            [x["site"] for x in port["visits"]],
                            [
                                "16-lavender",
                                "16-vermilion",
                                "16-one",
                                "16-slateport",
                                "16-lavender",
                            ],
                        )
                        for visit in port["visits"][:4]:
                            for info in visit["images"].values():
                                self.assertEqual(
                                    sha256(z.read(folder + "/" + info["arquivo"])).hexdigest(),
                                    info["sha256"],
                                )
                        steps, native = self.steps(z, folder + "/nativas", row["rom_sha256"])
                        self.assertIn(native["save"], [v.get("save") for v in port["visits"]])
                        self.assertEqual({k for k, v in steps.items() if "local" in v}, SCENES)
                        for name in SCENES:
                            scene = steps[name]
                            self.assertEqual(scene["badges"], [0, 0, 0])
                            self.assertNotIn(str(scene["local"]), scene["actors"])
                            self.assertFalse(scene["present"])
                        self.assertFalse(steps["silph"]["free"])
                        self.assertTrue(steps["retorno"]["free"])
                        self.assertEqual(steps["retorno"]["ilha"], 1)
                        self.assertNotIn("10", steps["retorno"]["actors"])


if __name__ == "__main__":
    unittest.main()
