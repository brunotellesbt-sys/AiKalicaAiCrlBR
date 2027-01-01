"""Testar a prova de #385 na base de #387 sem confundi-la com a ROM candidata."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from unittest import TestCase
from zipfile import ZipFile

# A descoberta isolada de Hoenn só inclui este diretório no caminho de importação.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stability"))
from gen1_4_downloads import rom_at_layer
from habitats_385 import ALERTS, CAVE, HERE, ROOT, path, survey, tables
from run import check_tower


class Habitats385(TestCase):
    def verify_route(self, lane, rows):
        expected = path(lane)
        if lane == CAVE:
            door = [[24, 27, 10, 2], [24, 28, 5, 18]]
            expected = door + expected + door[::-1]
        self.assertEqual([r["position"] for r in rows], expected)
        for r in rows:
            self.assertTrue(r["field"] and r["control"])
            self.assertEqual(r["pending"], 0)
            self.assertEqual(r["surf"], lane[1] == 1)

    def test_field(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed), ZipFile(HERE / f"{ed}.zip") as archive:
                raw = rom_at_layer(ROOT, ed, "gen1-4-duplas-galactic")
                plan = survey(raw)
                record = json.loads(archive.read("habitats.json"))
                self.assertEqual(record["rom"], sha256(raw).hexdigest())
                counts = Counter(r[0] for r in plan["markers"])
                self.assertEqual(record["area_counts"], [counts[n] for n in range(1, 494)])
                self.assertEqual(sum(counts.values()), 2374)
                self.assertEqual(len({r[0] for r in ALERTS}), 12)
                self.assertEqual(len(plan["lanes"]), 108)
                self.assertEqual([tuple(lane) for lane, _ in record["routes"]], plan["lanes"])
                for lane, rows in record["routes"]:
                    self.verify_route(tuple(lane), rows)
                expected = [(m, a, b) for b in range(3) for m, a, *_ in plan["lanes"] if a >= 0]
                self.assertEqual([(m, a, b) for m, a, b, _ in record["draws"]], expected)
                self.assertEqual(len(set().union(*plan["targets"].values())), 853)
                for file, text in tables(plan, record).items():
                    self.assertEqual((HERE / file).read_text(), text)
                self.assertEqual([r["species"] for r in record["wild"]], [152, 153, 154])
                for row in record["wild"]:
                    self.assertEqual(row["start"]["position"], [24, 27, 10, 2])
                    self.assertEqual(row["room"]["position"], [24, 28, 5, 18])
                    self.assertFalse(row["battle_flags"] & 8)
                    self.assertTrue(row["steps"])
                    for i, pos in enumerate(row["steps"]):
                        self.assertEqual(pos, [24, 28, 6, 18 - i % 2])
                for log in ("travel", "draws", "cave-0", "cave-1", "cave-2"):
                    data = json.loads(archive.read(log + ".json"))
                    self.assertIsNone(data["error"])
                    self.assertFalse(data["allocation_errors"])
                    self.assertTrue(data["samples"])
                final = json.loads(archive.read("final.json"))
                self.assertEqual(record["rom"], final["rom"])
                self.assertEqual([r["wait"] for r in final["tower"]], [0, 17])
                for result in final["tower"]:
                    data = json.loads(archive.read(f"final/tower-{result['wait']}/phases.json"))
                    self.assertEqual(result["phases"], check_tower(data))

    def test_live_lost_cave_keeps_coverage_and_avoids_trainer(self):
        raw = rom_at_layer(ROOT, "Normal", "gen1-4-mansao")
        saved, live = survey(raw), survey(raw, live=True)
        original = (0x240D, 0, 4, 5, "S")
        safe = (0x240D, 0, 4, 7, "L")
        self.assertIn(original, saved["lanes"])
        self.assertEqual(live["lanes"], [safe if lane == original else lane
                                         for lane in saved["lanes"]])
        self.assertEqual(live["targets"][safe], saved["targets"][original])

    def test_reject_missing_phase_and_blocked_return(self):
        with ZipFile(HERE / "Normal.zip") as archive:
            record = json.loads(archive.read("habitats.json"))
        plan = survey(rom_at_layer(ROOT, "Normal", "gen1-4-duplas-galactic"))
        lane, rows = record["routes"][0]
        rows[-1]["control"] = False
        with self.assertRaises(AssertionError):
            self.verify_route(tuple(lane), rows)
        record["draws"] = [r for r in record["draws"] if r[2] != 1]
        with self.assertRaisesRegex(ValueError, "Faltam sorteios"):
            tables(plan, record)
