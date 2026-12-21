"""Regressão de praias, canais de Surf, fauna e eventos da etapa das ilhotas."""
from collections import Counter
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "mods/hoenn/gen1-4-ilhotas-surf"
build = run_path(str(LAYER / "montar.py"))
from campanha import Campaign, EVENTS
from terreno import CHANNEL, DIRS, CORNERS, GRASS, adjacent, grid, plan
from fauna import rules
from nadadores import DIRECTIONS, sites


class Islets(TestCase):
    def test_field(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                old, game = Campaign(base), Campaign(rom)
                changes, islands = plan(old)
                self.assertEqual((len(changes), len(islands)), (64, 97))
                self.assertEqual(sum(len(p) for *_, p in islands), 1210)
                self.assertEqual(sum(k in CHANNEL for k, *_ in islands), 7)
                for k, rows in changes.items():
                    origin = grid(old, k)
                    for x, y, a, b in rows:
                        self.assertEqual(origin[x, y], a)
                        origin[x, y] = b
                    self.assertEqual(origin, grid(game, k))
                for k, _, interior, points in islands:
                    self.assertGreater(interior, 4)
                    self.assertGreaterEqual(len(points), 5)
                    terrain, events = grid(game, k), old.map(k)
                    occupied = {(e["x"], e["y"]) for typ in EVENTS for e in events[typ]}
                    self.assertFalse(occupied.intersection(points))
                    for p in points:
                        self.assertEqual(terrain[p], GRASS)
                        for q in adjacent(p, DIRS + CORNERS):
                            self.assertNotEqual(terrain[q] >> 12, 1)
                self.check_trainers(base, old, rom, game)
                self.check_grass(base, rom, changes)

    def check_trainers(self, base, old, rom, game):
        jobs = sites(old)
        added = Counter(k for k, *_ in jobs)
        self.assertEqual((len(jobs), len(added)), (64, 56))
        self.assertEqual((added[96, 9], added[96, 12]), (4, 6))
        numbers = set()
        for k in added:
            before, after = old.map(k), game.map(k)
            src, dst = before["object_events"], after["object_events"]
            self.assertEqual(src, dst[:len(src)])
            self.assertEqual(len(dst), len(src) + added[k])
            self.assertEqual(before["connections"], after["connections"])
            if k not in CHANNEL:
                self.assertFalse(any(e.get("trainer_type") == "TRAINER_TYPE_1" for e in src))
            self.assertEqual(len(dst), len({e["journey_local_id"] for e in dst}))
            water = grid(game, k)
            for e in dst[len(src):]:
                self.assertEqual(e["elevation"], 1)
                x, y = e["x"], e["y"]
                dx, dy = DIRECTIONS[int(e["movement_type"].split("_")[-1]) - 7]
                for j in range(-1, 5):
                    for s in (-1, 0, 1):
                        self.assertIn(water[x+dx*j-dy*s, y+dy*j+dx*s], (0x112B, 0x1170))
                script = int(e["script"].split("_")[-1], 16) - 0x08000000
                numbers.add(unpack_from("<H", rom, script + 3)[0])
        self.assertEqual(numbers, set(range(1903, 1967)))
        self.assertEqual(rom[0x4F3F04:0x50C190], base[0x4F3F04:0x50C190])

    def check_grass(self, base, rom, changes):
        def pools(raw):
            return {(mid, a): ids[:n] for mid, a, n, *ids in
                    rules["rows"](raw, rules["POOLS"], rules["POOL"]) if n}

        previous, final = pools(base), pools(rom)
        self.assertTrue(all(final[key] == value for key, value in previous.items()))
        self.assertEqual(len(final) - len(previous), 37)
        for group, num in changes:
            owner = rules["owner"](rom, group*256 + num)
            choices = final[owner, 0]
            self.assertEqual(len(choices), 20)
            self.assertIn(len(set(choices)), range(4, 7))
            self.assertEqual(sum(n*5 for n in Counter(choices).values()), 100)
