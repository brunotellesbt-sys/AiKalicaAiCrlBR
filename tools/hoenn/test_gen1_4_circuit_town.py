"""B1. Proteger os eventos, o porto e os demais usuários do banco de Cerulean."""

from pathlib import Path
from runpy import run_path
from struct import pack_into
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "porymap"))
from campanha import Campaign
from mapa import pointer, unpack_tiles
from revisar_tiles import load, analyze


ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-circuit-town"
build = run_path(str(PACK / "montar.py"))


class CircuitTown(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pair = {ed: rom_at_layer(ROOT, ed, PACK.name) for ed in ("Normal", "Hard")}

    def test_regenerate_both_editions(self):
        for ed, data in self.pair.items():
            with self.subTest(edition=ed):
                original = build["parent"](data, ed)
                self.assertEqual(build["install"](original, ed), data)
                self.assertEqual(len(data), len(original))
                before, after = Campaign(original), Campaign(data)
                self.assertEqual(before.headers, after.headers)
                self.assertEqual(before.map((37, 44)), after.map((37, 44)))
                self.assertEqual(before.lids, after.lids)
                self.assertEqual(before.lids[37, 44], 516)
                buf, edits, sizes = build["prepare"](before)
                self.assertEqual(sizes["cells"], 58)
                grid = pointer(original, before.layouts[516] + 12)
                check = bytearray(buf)
                for x, y, _, word in edits:
                    self.assertTrue(43 <= x <= 60 and 1 <= y <= 11)
                    self.assertFalse(9 <= y <= 11 and (43 <= x <= 48 or 54 <= x <= 59))
                    pack_into("<H", check, grid + 2 * (x + 72 * y), word)
                self.assertEqual(data, check)
                self.assertEqual(original[:0x34C3C7], data[:0x34C3C7])
                self.assertEqual(original[build["END"] :], data[build["END"] :])
                self.assertEqual(
                    len(unpack_tiles(original, build["GFX"])),
                    len(unpack_tiles(data, build["GFX"])),
                )

    def test_neighboring_maps(self):
        data = self.pair["Normal"]
        original = build["parent"](data, "Normal")
        before, after = Campaign(original), Campaign(data)
        shared = {
            lid
            for lid, addr in before.layouts.items()
            if pointer(original, addr + 20) == build["BANK"]
        }
        self.assertEqual(shared, {484, 495, 496, 500, 515, 516})
        for lid in shared - {516}:
            self.assertEqual(before.layout(lid), after.layout(lid))
        bank = build["BANK"]
        for off, stride in [(12, 16), (16, 4)]:
            a, b = pointer(original, bank + off), pointer(data, bank + off)
            length = build["OLD_COUNT"] * stride
            self.assertEqual(original[a : a + length], data[b : b + length])

    def test_walkway_and_pc(self):
        grid, art, info, changes = load(self.pair, (37, 44))
        report = analyze(grid, art, (39, 0, 71, 19), info, changes, [], [])
        self.assertEqual(report["alertas"], [])
        self.assertEqual(art.attr(grid.tile(45, 4)) & 511, 0x83)
        self.assertEqual(grid.word(45, 4) & 0xC00, 0x400)
        path = {(x, 6) for x in range(42, 61)} | {(x, 5) for x in [45, 48, 51]}
        path.update((60, y) for y in range(7, 11))
        path.update((x, 10) for x in range(60, 65))
        path.update((64, y) for y in range(11, 16))
        for point in path:
            self.assertFalse(grid.word(*point) & 0xC00, point)
        for door, behavior in [((51, 4), 0x69), ((64, 9), 0x60)]:
            self.assertEqual(art.attr(grid.tile(*door)) & 511, behavior)
