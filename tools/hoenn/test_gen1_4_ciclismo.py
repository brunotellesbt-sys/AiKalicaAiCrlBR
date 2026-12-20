"""Conferir as duas edições entregues, o caminho e os limites com o PR #306."""

from collections import deque
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-ciclismo"
PROOFS = ROOT / "Aqui/provas-ia2-gen1-4/ciclismo"
BUILD = run_path(str(PACK / "montar.py"))
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
from atlas_journey import read, chart
from mapa import terrain


def grid(game, key):
    w, h, raw, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return [unpack_from(f"<{w}H", raw, 2 * w * y) for y in range(h)]


def reach(start, allowed):
    todo = deque([start])
    seen = set()
    while todo:
        x, y = todo.popleft()
        if (x, y) in seen or (x, y) not in allowed:
            continue
        seen.add((x, y))
        todo.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    return seen


class Ciclismo(TestCase):
    def test_integration(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, PACK.name)
                old = BUILD["parent"](rom, ed)
                self.assertEqual(BUILD["install"](old, ed), rom)
                game, base = Campaign(rom), Campaign(old)
                self.assertEqual(game.headers.keys() - base.headers.keys(), {(96, 12)})
                self.assertEqual(len(game.headers), 1 + len(base.headers))
                for k in base.headers:
                    if k not in {(37, 36), (96, 9), (10, 1), (41, 6)}:
                        self.assertEqual(game.map(k), base.map(k), k)
                for lid, off in base.layouts.items():
                    if lid not in (509, 1836):
                        self.assertEqual(terrain(rom, off), terrain(old, off), lid)
                self.check_water(base, game)
                self.check_shops(base, game)
                self.assertEqual(chart(rom), (PACK / "atlas.png").read_bytes())
                for scale in (1, 2):
                    pixels = read(old, scale)
                    for y in range(40, 50):
                        x = 65 if y < 48 else 64
                        for i in range(scale):
                            for j in range(scale):
                                pixels[
                                    224 * scale * (y * scale + i) + x * scale + j
                                ] = 2
                    self.assertEqual(read(rom, scale), pixels)

    def check_water(self, base, game):
        for k, way, offset in [((96, 9), "down", -48), ((37, 36), "up", 32)]:
            self.assertEqual(
                game.map(k)["connections"],
                base.map(k)["connections"]
                + [dict(direction=way, offset=offset, map=game.ids[96, 12])],
            )
            opposite = "up" if way == "down" else "down"
            self.assertIn(
                dict(direction=opposite, offset=-offset, map=game.ids[k]),
                game.map((96, 12))["connections"],
            )
        self.assertEqual(game.lids[96, 12], 1837)
        self.assertTrue(game.map((96, 12))["show_map_name"])
        self.assertEqual(game.data[BUILD["routes"]["INDEX"] + 6 * 128 + 12], 97)
        north, water, south = [grid(game, k) for k in ((96, 9), (96, 12), (37, 36))]
        allowed = {
            (x, y)
            for y, row in enumerate(water)
            for x, v in enumerate(row)
            if v in (0x112A, 0x112B, 0x112C)
        }
        self.assertEqual(reach((19, 79), allowed), allowed)
        for x in range(12, 25):
            self.assertTrue(all(north[y][x] == 0x112B for y in range(66, 70)))
            self.assertIn((x + 48, 0), allowed)
        for x in range(50, 58):
            self.assertEqual(water[-1][x - 32], south[0][x])
            self.assertIn((x - 32, 79), allowed)
        self.assertTrue(all(south[y][51] >> 12 == 3 for y in range(5, 10)))

    def check_shops(self, base, game):
        for k in ((10, 1), (41, 6)):
            room = game.map(k)
            self.assertEqual(room["warp_events"], base.map(k)["warp_events"])
            actors = room["object_events"]
            self.assertEqual([o["journey_local_id"] for o in actors], list(range(1, 8)))
            spots = {(o["x"], o["y"]) for o in actors}
            self.assertEqual(len(spots), 7)
            floor = {
                (x, y)
                for y, row in enumerate(grid(game, k))
                for x, v in enumerate(row)
                if not v & 0xC00
            }
            self.assertLessEqual(spots, floor)
            accessible = reach((3, 7) if k == (10, 1) else (5, 7), floor - spots)
            for i, o in enumerate(actors):
                x, y = o["x"], o["y"]
                if k == (41, 6) and i == 0:
                    self.assertIn((x, y + 2), accessible)  # balcão
                else:
                    self.assertTrue(
                        {(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)} & accessible
                    )
                if i:
                    self.assertEqual(
                        o["graphics_id"], f"OBJ_EVENT_GFX_{56 + (i - 1) % 2}"
                    )
        for start in (819, 1660):
            for i in range(7):
                off = 0x4DBC78 + 52 * (start + i)
                self.assertEqual((game.data[off + 30] >> 3) & 7, 4 if i == 6 else 3)
                self.assertEqual(base.data[off : off + 52], bytes(52))
