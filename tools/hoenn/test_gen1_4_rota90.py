"""Reproduzir somente a camada histórica #357 e suas provas de campo.

A entrega atual é verificada por tools/stability/decisoes.py.
"""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
import sys
import unittest
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-rota90"
sys.path.insert(0, str(ROOT / "tools/porymap"))
import atlas_journey as atlas
from campanha import Campaign

build = run_path(str(MOD / "montar.py"))


def grid(game, key):
    desc, raw, *_ = game.layout(game.lids[key])
    return list(iter_unpack(f"<{desc['width']}H", raw))


class Rota90(unittest.TestCase):
    def test_surf_and_map(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                parent = build["parent"](rom, edition)
                self.assertEqual(build["install"](parent, edition), rom)
                game = Campaign(rom)
                before = Campaign(parent)
                keys = {v: k for k, v in game.ids.items()}

                def links(k):
                    return {
                        (c["direction"], c["offset"], keys[c["map"]])
                        for c in game.map(k)["connections"] or []
                    }

                self.assertIn(("down", 0, (94, 62)), links((94, 25)))
                self.assertIn(("up", 0, (94, 25)), links((94, 62)))
                self.assertNotIn(("down", 47, (94, 62)), links((0, 44)))
                self.assertIn(("left", 1, (94, 59)), links((94, 49)))
                self.assertIn(("right", -1, (94, 49)), links((94, 59)))
                self.assertEqual(
                    [dest for d, _, dest in links((94, 25)) if d == "left"],
                    [(94, 52)],
                )
                self.assertFalse(any(d == "right" for d, _, _ in links((0, 44))))
                self.assertIn(("left", 0, (0, 45)), links((0, 44)))
                self.assertIn(("up", 0, (0, 43)), links((0, 44)))
                self.assertIn(("left", 15, (94, 52)), links((94, 25)))
                self.assertIn(("dive", 0, (0, 54)), links((0, 44)))
                self.assertEqual(grid(game, (0, 44))[39][40:64], (0x15F9,) * 24)
                junction = grid(game, (94, 25))
                self.assertEqual(len(junction), 29)
                self.assertTrue(all(row[79] == 0x15F9 for row in grid(game, (0, 44))))
                self.assertTrue(all(row[0] == 0x15F9 for row in junction[:16]))
                self.assertTrue(all(row[0] == 0x1170 for row in junction[16:22]))
                for row in junction[22:]:
                    self.assertEqual(row[1:7], (0x1170,) * 6)
                self.assertEqual(grid(game, (94, 62))[0][1:7], (0x1170,) * 6)
                for n, y, water in [
                    (49, 1, 0x112B),
                    (50, 1, 0x112B),
                    (51, 1, 0x112B),
                    (27, 11, 0x1170),
                    (52, 1, 0x1170),
                ]:
                    rows = grid(game, (94, n))
                    self.assertTrue(all(set(row) == {water} for row in rows[y : y + 6]))
                self.assertEqual(grid(game, (94, 49))[15][25:31], (0x112B,) * 6)
                for k in [(94, 66), (94, 88), (24, 99), (24, 100), (26, 4), (26, 14)]:
                    self.assertEqual(game.map(k), before.map(k))
                    self.assertEqual(grid(game, k), grid(before, k))
                entries = [
                    (e["x"], e["y"], keys[e["dest_map"]])
                    for e in game.map((94, 88))["warp_events"]
                ]
                self.assertEqual(entries, [(16, 17, (24, 100))])
                for idx, k, xy in [
                    (44, 44, (128, 96)),
                    (56, 0x1A04, (115, 104)),
                    (212, 0x1864, (119, 105)),
                    (213, 0x1863, (119, 105)),
                ]:
                    self.assertEqual(
                        unpack_from("<HxxBB", rom, 0x4E24C8 + 12 * idx), (k, *xy)
                    )
                for z in (1, 2):
                    pixels = atlas.read(rom, z)
                    old = atlas.read(parent, z)
                    for i, (a, b) in enumerate(zip(old, pixels)):
                        if a != b:
                            y, x = divmod(i, 224 * z)
                            x, y = x // z, y // z
                            self.assertTrue(
                                114 <= x < 122 and 101 <= y <= 107
                            )

                    def color(x, y):
                        return pixels[z * (y * 224 * z + x)]

                    self.assertEqual(color(115, 104), 9)
                    self.assertEqual(color(119, 106), 15)
                    for y in range(96 * z, 97 * z):
                        p = y * 224 * z + 119 * z
                        self.assertEqual(pixels[p : p + 9 * z], bytes([1]) * (9 * z))
                    self.assertTrue(all(color(x, 98) == 2 for x in range(116, 129)))
                    self.assertTrue(all(color(119, y) == 2 for y in range(99, 105)))
                    self.assertTrue(all(color(128, y) == 2 for y in range(96, 101)))

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                data = rom_at_layer(ROOT, ed, MOD.name)
                before, after = [
                    json.loads(z.read(f"{tag}/run.json")) for tag in ("antes", "depois")
                ]
                self.assertEqual(after["sha256"], sha256(data).hexdigest())
                self.assertEqual(
                    before["sha256"], sha256(build["parent"](data, ed)).hexdigest()
                )
                for zoom in (1, 2):
                    key = f"cursoratlas-{zoom}x-GPS"
                    self.assertEqual(before[key], [125, 99])
                    self.assertEqual(after[key], [125, 98])
                self.assertEqual(after["frontier-cursor"][0], 56)
                self.assertEqual(after["artisan-cursor"][0], 212)
                self.assertEqual(after["continue-zigue"], [94, 49, 12, 4])
                self.assertEqual(after["continue-borda"], [0, 44, 51, 38])
                self.assertEqual(after["continue-leste"], [0, 44, 78, 34])
                self.assertEqual(after["continue-oeste"], [94, 25, 1, 10])
                self.assertEqual(after["continue-normal"], [94, 25, 2, 19])
                steps = after["steps"]
                for i in range(6):
                    for a, d, b, back in [
                        ([94, 25, 1 + i, 28], "D", [94, 62, 1 + i, 0], "U"),
                        ([94, 59, 31, i], "R", [94, 49, 0, 1 + i], "L"),
                        ([94, 49, 31, 1 + i], "R", [94, 50, 0, 1 + i], "L"),
                        ([94, 51, 2, 1 + i], "R", [94, 27, 0, 11 + i], "L"),
                        ([94, 49, 25 + i, 15], "D", [94, 66, 1 + i, 0], "U"),
                        ([94, 27, 27, 11 + i], "R", [94, 52, 0, 1 + i], "L"),
                        ([94, 52, 0, 1 + i], "R", [94, 25, 0, 16 + i], "L"),
                    ]:
                        self.assertIn([a, d, b], steps)
                        self.assertIn([b, back, a], steps)
                self.assertEqual(steps[-1], [[24, 100, 11, 17], "D", [94, 88, 16, 18]])
                self.assertEqual(steps[-2], [[94, 88, 16, 18], "U", [24, 100, 11, 17]])
                for reef, direction in [([0, 44, 51, 38], "D"), ([0, 44, 78, 34], "R")]:
                    self.assertIn([reef, direction, reef], steps)
                start = [94, 25, 1, 10]
                journey = steps[steps.index([start, "L", start]) + 1 :]
                self.assertEqual(journey[0], [start, "R", [94, 25, 2, 10]])
                for prev, nxt in zip(journey, journey[1:]):
                    self.assertEqual(prev[2], nxt[0])
                self.assertEqual(after["partida"], after["cursor"])
                self.assertEqual(after["canal"], [94, 27, 12, 14])
                positions = [step[0] for step in journey]
                i = positions.index(after["partida"])
                self.assertEqual(positions[i + 4], after["canal"])
                self.assertIn(after["93"], positions[:i])
                self.assertIn([94, 49, 30, 4], positions[i:])
                self.assertIn(after["praia"], positions[i:])
