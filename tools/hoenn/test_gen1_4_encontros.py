"""Verificar os pesos escritos, as famílias permitidas e o guia do jogador."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "mods/hoenn/gen1-4-encontros"
M = run_path(str(E / "montar.py"))
PLAN = M["parse"]()


class Encontros(TestCase):
    def test_coverage(self):
        self.assertTrue(set(range(16, 50)) <= PLAN.keys())
        self.assertTrue({37 * 256 + n for n in range(19, 62)} <= PLAN.keys())
        self.assertEqual(len(PLAN), 355)
        self.assertEqual(
            Counter(a for methods in PLAN.values() for a in methods), {0: 69, 1: 343, 3: 343}
        )
        self.assertEqual(Counter(PLAN[34][3]), {318: 13, 129: 6, 349: 1})
        self.assertEqual(set(PLAN[16]), {0})
        self.assertEqual(set(PLAN[20]), {1, 3})
        for methods in PLAN.values():
            for a, weights in methods.items():
                self.assertEqual(len(weights), 20)
                self.assertIn(len(set(weights)), {0: range(4, 7), 1: range(3, 6), 3: range(2, 4)}[a])
                self.assertGreater(len(set(Counter(weights).values())), 1)

    def test_pair(self):
        for ed in ("Normal", "Hard"):
            data = rom_at_layer(ROOT, ed, E.name)
            base = M["parent"](data, ed)
            self.assertEqual(M["install"](base, ed), data)
            self.assertEqual(M["prepare"](base, ed), data)
            old = set()
            seen = set()
            for mid, a, n, *ids in M["rows"](base, M["POOLS"], M["POOL"]):
                if n and a in (0, 1, 3):
                    old.update(ids[:n])
            self.assertEqual(len(old), 200)
            for mid, a, n, *ids in M["rows"](data, M["POOLS"], M["POOL"]):
                if mid in PLAN and n and a in (0, 1, 3):
                    self.assertEqual(ids[:n], PLAN[mid][a])
                    seen.add((mid, a))
            self.assertEqual(len(seen), 755)
            for prev, after in zip(*(M["rows"](src, M["AREA"], M["POINT"]) for src in (base, data))):
                if prev[4]:
                    self.assertEqual(prev, after)
            with patch.dict(sys.modules), patch.object(sys, "path", [str(E), *sys.path]):
                sys.modules.pop("montar", None)
                guide = run_path(str(E / "documentar.py"))["guide"]
                self.assertTrue((E / "README.md").read_text().endswith(guide(data)))

    def test_draws(self):
        with ZipFile(E / "sorteios.zip") as z:
            for ed in ("Normal", "Hard"):
                data = rom_at_layer(ROOT, ed, E.name)
                report = json.loads(z.read(ed + ".json"))
                self.assertEqual(report["rom"], sha256(data).hexdigest())
                self.assertEqual(len(report["fases"]), 3)
                self.assertEqual(len(report["areas"]), 532)
                for key, target in report["areas"].items():
                    self.assertEqual(M["owner"](data, int(key)), target)
                    self.assertIn(target, PLAN)
                for draws in report["fases"]:
                    self.assertEqual(set(map(int, draws)), set(PLAN))
                    total = 0
                    for key, methods in PLAN.items():
                        self.assertEqual(set(map(int, draws[str(key)])), set(methods))
                        for area, weights in methods.items():
                            freq = draws[str(key)][str(area)]
                            possible = set.union(
                                *(set.union(*M["stages"](data, n)) for n in set(weights))
                            )
                            self.assertTrue(set(map(int, freq)) <= possible)
                            self.assertGreaterEqual(sum(freq.values()), 3)
                            total += sum(freq.values())
                    self.assertEqual(total, 2729)
