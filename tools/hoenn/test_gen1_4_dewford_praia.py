"""Manter as duas margens da ponte e as câmeras do porto coerentes."""

import json
import unittest
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-dewford-praia"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer

TOWN, WEST, EAST, ISLAND = build["MAPS"]


def grid(game, k):
    desc, raw, *_ = game.layout(game.lids[k])
    return list(iter_unpack(f"<{desc['width']}H", raw))


class Dewford(unittest.TestCase):
    def test_coast(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                prior = build["parent"](rom, ed)
                self.assertEqual(build["install"](prior, ed), rom)
                game, base = Campaign(rom), Campaign(prior)
                town, west, east, island = [grid(game, k) for k in build["MAPS"]]

                def attr(t, rom=rom, game=game):
                    n = t & 1023
                    ptr = pointer(rom, game.layouts[23] + (16 if n < 512 else 20))
                    return unpack_from(
                        "<H", rom, pointer(rom, ptr + 16) + 2 * (n % 512)
                    )[0]

                for k in build["MAPS"]:
                    self.assertEqual(
                        game.map(k)["object_events"], base.map(k)["object_events"]
                    )
                    for row in grid(game, k):
                        for t in row:
                            if t & 1023 in (0x239, 0x243, 0x23A, 0x2E8):
                                self.assertTrue(t & 0xC00)
                self.assertEqual(west[9][75:] + island[1][:13], (0x46E8,) * 18)
                self.assertEqual(west[15][77:], (0x324A, 0x324B, 0x324C))
                self.assertTrue(all(t & 0x400 for t in west[16][77:]))
                self.assertEqual(town[10][15:] + east[10][:3], (0x311C,) * 8)
                for t in (east[15][0], east[15][3]):
                    self.assertTrue(t & 0x400)
                    self.assertEqual(attr(t) >> 12, 1)
                # As duas metades da pedra deixam o mar sob a espuma.
                def art(t):
                    n = t & 1023
                    bank = pointer(rom, game.layouts[23] + (16 if n < 512 else 20))
                    return unpack_from(
                        "<8H", rom, pointer(rom, bank + 12) + 16 * (n % 512)
                    )

                self.assertEqual(east[18][8:11], (0x16EC, 0x16EE, 0x15F9))
                left, right = map(art, east[18][8:10])
                self.assertEqual(left[:4], art(0x170)[:4])
                self.assertEqual(right[:4], left[:4])
                self.assertEqual(left[4::2], art(0x11D)[4::2])
                self.assertEqual((left[5], right[4], left[7], right[6]), art(0x1F9)[4:])
                for x in range(8, 12):
                    self.assertTrue(east[18][x] & 0x400)
                    self.assertEqual(east[17][x], 0x1170)
                for site, size in [(0x1516F6, 8), (0x151978, 10)]:
                    code = rom[site : site + size]
                    sea = code[-4] + code[-2]
                    self.assertEqual(sea, 0x170)
                    self.assertEqual(sea - code[0] - 1, 0x125)

                self.assertEqual(east[15][4], 0x32ED)
                self.assertEqual(art(east[15][4])[4:], art(0x11C)[4:])
                for t in east[15][3:5]:
                    self.assertEqual(art(t)[:4], art(0x124)[:4])
                before = grid(base, EAST)
                for y in range(3, 16):
                    self.assertEqual(
                        east[y][4:8] if 3 < y < 15 else east[y][5:7],
                        before[y][4:8] if 3 < y < 15 else before[y][5:7],
                    )
                for x, y in [
                    (2, 6),
                    (3, 6),
                    (8, 6),
                    (9, 6),
                    (3, 4),
                    (3, 5),
                    (9, 4),
                    (3, 10),
                    (3, 11),
                    (7, 15),
                    (7, 16),
                ]:
                    self.assertEqual(east[y][x] >> 10, 4)
                    self.assertEqual(attr(east[y][x]) & 255, 0x15)
                with ZipFile(MOD / "provas" / (ed + ".zip")) as z:
                    test = json.loads(z.read("teste.json"))
                    self.assertEqual(test["depois"], sha256(rom).hexdigest())
                    log = test["campo-depois"]
                    self.assertEqual(log["continue"], [0, 22, 2, 5, False])
                    self.assertEqual(test["campo-antes"]["recife"], [0, 22, 8, 18, True])
                    self.assertEqual(log["recife"], [0, 22, 8, 17, True])
                    self.assertEqual(log["retorno"], log["recife"])
                    self.assertEqual(log["farol"], [0, 21, 78, 15, False])
                    for x in (2, 8):
                        self.assertEqual(log[f"surf{x}"], [0, 22, x, 6, True])
                        self.assertEqual(log[f"pesca{x}"], [0, 22, x, 5, False])


if __name__ == "__main__":
    unittest.main()
