"""Offline replay of #236. Keep both failures on #233 and the fixed samples."""

import json
from pathlib import Path
from runpy import run_path
import unittest
from zipfile import ZipFile

from gen1_4_downloads import CURRENT

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-ocupacao-silph"
QA = ROOT / "Aqui/ia6-kanto/ocupacao-silph"
PATCH = run_path(str(PACK / "montar.py"))
RELEASE = json.loads((PACK / "manifest.json").read_bytes())
CONFLICTS = run_path(str(QA.parent / "chamada-portos/ocupacao.py"))["conflicts"]
SCRIPTS = (
    0x342CA6,
    0x33085E,
    0x3308C6,
    0x330D01,
    0x330EF0,
    0x331144,
    0x331627,
    0x331ABD,
    0x332528,
    0x3327DF,
    0x332A71,
    0x332C34,
    0x333369,
)
EARLY = {
    "zero",
    "seis-mistas",
    "cinco-kanto",
    "seis-sem-celadon",
    "seis-sem-missao",
    "seis-sem-fuji",
}


class Silph(unittest.TestCase):
    def test_only_map_scripts(self):
        for ed, row in RELEASE.items():
            data = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            start = PATCH["START"]
            self.assertEqual(
                PATCH["sha"](data[start : start + row["code_size"]]), row["code_sha256"]
            )
            if ROOT / CURRENT != PACK / "manifest.json":
                continue
            # Removing exactly the added code, 13 map tables and 2 event pointers
            # must reproduce the unmodified Moon-Dream download, including terrain.
            base = bytearray(data)
            base[start : PATCH["LIMIT"]] = bytes(PATCH["LIMIT"] - start)
            for mid, addr in zip(PATCH["MAPS"], SCRIPTS, strict=True):
                h = PATCH["map_header"](data, mid)
                base[h + 8 : h + 12] = PATCH["address"](addr)
            for off, addr in [(0x12B6F10, 0x331AF5), (0x12B6F20, 0x331B01)]:
                base[off : off + 4] = PATCH["address"](addr)
            self.assertEqual(PATCH["sha"](base), row["parent_sha256"])
            self.assertEqual(PATCH["install"](bytes(base), ed), data)
            with self.assertRaises(ValueError):
                PATCH["install"](data, ed)

    def test_windows_and_door(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:
                self.assertIsNone(z.testzip())
                for original in (True, False):
                    sha = row["parent_sha256" if original else "rom_sha256"]
                    run = json.loads(z.read("base.json" if original else "fases.json"))
                    self.assertEqual(run["rom"], sha)
                    self.assertEqual(
                        set(run["fases"]), EARLY | {"seis", "seis-outra-ordem", "apos-vitoria"}
                    )
                    for name, entry in run["fases"].items():
                        phase = entry["antes"]
                        self.assertEqual(phase, entry["apos_continue"])
                        expected = name in ("seis", "seis-outra-ordem")
                        self.assertEqual(phase["vitoria_181b"], name == "apos-vitoria")
                        self.assertEqual(phase["ocupacao_esperada"], expected)
                        show = expected or (original and name in EARLY)
                        self.assertEqual(bool(phase["rockets_na_camera"]), show)
                        self.assertNotEqual(bool(phase["civis_na_camera"]), show)
                    rows = json.loads(
                        z.read(("anterior" if original else "entrada") + "/entrada.json")
                    )
                    self.assertEqual(len(list(CONFLICTS(rows))), 8 if original else 0)
                    self.assertEqual({r["rom"] for r in rows}, {sha})
                    if not original:
                        self.assertTrue(
                            all(
                                r["loc"] == [35, 47] and r["xy"] == [8, 20] and r["free"]
                                for r in rows
                            )
                        )

    def test_campaign(self):
        for ed, row in RELEASE.items():
            with ZipFile(QA / f"{ed}.zip") as z:

                def steps(group):
                    report = json.loads(z.read(group + "/resultado.json"))
                    self.assertEqual(
                        report["rom"], row["parent_sha256" if group == "legado" else "rom_sha256"]
                    )
                    self.assertTrue(report["controles"])
                    for s in report["etapas"]:
                        if "screen" in s:
                            self.assertTrue(
                                z.read(group + "/" + s["screen"]["arquivo"]).startswith(b"\x89PNG")
                            )
                    return report["etapas"]

                def screens(group):
                    return {s["name"]: s for s in steps(group) if "name" in s}

                for name, ids in [
                    ("antes", range(9, 15)),
                    ("durante", range(1, 9)),
                    ("depois", range(9, 15)),
                ]:
                    self.assertEqual(
                        {
                            int(n)
                            for r in screens(name).values()
                            for n in r["actors"]
                            if 1 <= int(n) <= 14
                        },
                        set(ids),
                    )
                self.assertEqual(screens("travessia")["volta-5"]["screen"]["xy"], [10, 27])
                legacy = screens("legado")
                self.assertEqual(legacy["cartao-migrado"]["candidate"], row["rom_sha256"])
                self.assertIn("8", legacy["cartao-base"]["actors"])
                self.assertNotIn("8", legacy["cartao-migrado"]["actors"])
                b = screens("predio")
                for name in ["elevador", "escada"] + [f"andar-{i}" for i in range(3, 12)]:
                    self.assertFalse(b[name]["free"])
                    self.assertEqual(set(b[name]["actors"]), {"255"})
                    self.assertTrue(b[name + "-volta"]["free"])
                    self.assertEqual(b[name + "-volta"]["screen"]["grupo_numero"], [35, 47])
                fights = [
                    (r["treinador"], r["resultado"])
                    for group in ("missao", "alianca")
                    for r in steps(group)
                    if "duelo" in r
                ]
                self.assertEqual(fights, [(1188, 1), (1103, 2), (1103, 1), (1548, 1)])
                mission = screens("missao")
                self.assertEqual(mission["derrota-continue"]["flags"], [False, True, True, True])
                self.assertEqual(mission["vitoria-continue"]["flags"], [True, False, True, True])
                self.assertTrue(screens("alianca")["hoenn"]["archie"])
                for i in (4, 5):
                    scene = screens("setima")[f"sem-rival-{i}"]
                    self.assertTrue(scene["free"])
                    self.assertNotIn("1", scene["actors"])
                    self.assertEqual(scene["rival"], 0)


if __name__ == "__main__":
    unittest.main()
