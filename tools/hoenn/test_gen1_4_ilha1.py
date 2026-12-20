"""Conferir o contorno de Sevii sem mudar a saída da Rota 66."""

from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-ilha1"
build = run_path(str(MOD / "montar.py"))
from atlas_journey import read
from campanha import Campaign, EVENTS, pointer


class Sevii(TestCase):
    def test_enseadas(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, MOD.name)
            before = build["parent"](raw, ed)
            self.assertEqual(raw, build["install"](before, ed))
            game = Campaign(raw)

            def tile(n, x, y):
                layout = game.layouts[game.lids[37, n]]
                w = unpack_from("<I", raw, layout)[0]
                return unpack_from(
                    "<H", raw, pointer(raw, layout + 12) + 2 * (w * y + x)
                )[0]

            for key, rows in build["cells"]().items():
                m = game.map(key)
                events = {(e["x"], e["y"]) for group in EVENTS for e in m[group]}
                for x, y, _, b in rows:
                    self.assertNotIn((x, y), events)
                    self.assertEqual(tile(key[1], x, y), b)
            for n, j, side, offset in [(46, 45, "up", 32), (45, 46, "down", -32)]:
                self.assertIn(
                    dict(map=game.ids[37, j], direction=side, offset=offset),
                    game.map((37, n))["connections"],
                )
            self.assertEqual(tile(45, 1, 139), 0x1643)
            self.assertTrue(all(tile(46, x, 0) & 0xC00 for x in range(32, 40)))
            self.assertTrue(all(tile(56, x, 89) & 0xC00 for x in range(18, 25)))
            self.assertEqual(
                [x for x in range(48) if not tile(15, x, 39) & 0xC00],
                list(range(9, 15)),
            )
            self.assertEqual(
                [tile(15, x, y) for x, y in [(1, 5), (34, 39)]], [0x1643] * 2
            )
            for s in (1, 2):
                pixels = read(before, s)
                for y in range(63 * s, 66 * s):
                    for x in range(160 * s, 161 * s):
                        i = y * 224 * s + x
                        if pixels[i] == 2:
                            pixels[i] = 1
                self.assertEqual(read(raw, s), pixels)
