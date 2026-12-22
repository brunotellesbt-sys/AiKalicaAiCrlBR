"""Colisão do porto, contornos de Surf e ida e volta dos patches Gen 1–4."""
from pathlib import Path
from runpy import run_path
from struct import unpack
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-recifes-sul"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
from divisas_tiles import projections

build = run_path(str(MOD / "montar.py"))


def rows(game, key):
    info, data, _, _ = game.layout(game.lids[key])
    width = info["width"]
    values = unpack(f"<{len(data) // 2}H", data)
    return [values[x:x + width] for x in range(0, len(values), width)]


class RecifesSul(TestCase):
    def test_both_editions(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
                old = build["parent"](data, ed)
                self.assertEqual(build["install"](old, ed), data)
                game = Campaign(data)
                port = rows(game, (37, 44))
                before = rows(Campaign(old), (37, 44))
                self.assertEqual(port[5][60:62], (0x04EC, 0x04FD))
                self.assertEqual(port[6][60], 0x04FC)
                self.assertEqual(port[6][61:68], tuple(v | 0x400 for v in before[6][61:68]))
                self.assertEqual(port[9][64], before[9][64])
                self.assertFalse(port[7][60] & 0xC00)

                west, east, r130, r131 = (rows(game, (0, n)) for n in (41, 42, 45, 46))
                self.assertTrue(all(row[1] == 0x15F9 for row in west[:79]))
                self.assertEqual(west[78][1:36], (0x15F9,) * 35)
                for y in (78, 79):
                    self.assertEqual(west[y][35:43], (0x15F9,) + (0x1170,) * 6 + (0x15F9,))
                self.assertEqual(west[78][42:] + east[78][:8], (0x15F9,) * 46)
                self.assertEqual(west[77][33:36], (0x748, 0x749, 0x74A))
                self.assertEqual(west[77][38:42], (0x748, 0x749, 0x749, 0x74A))
                self.assertEqual(west[77][53:56], (0x749,) * 3)
                self.assertEqual(r131[33][49:51], (0x558, 0x559))
                self.assertEqual(r131[33][52:54], (0x157D, 0x157E))
                self.assertEqual(r130[37][51:60], (0x479,) * 9)
                self.assertEqual(r130[38][43:], (0x15F9,) * 37)
                self.assertEqual(r131[39][48:] + r130[39][:11], (0x1170,) * 23)
                # Em cada direção, a câmera deve mostrar a mesma barreira.
                self.assertTrue({(x, 40) for x in range(-7, 11)} <= projections(data, (0, 45)))
                self.assertTrue({(x, -2) for x in range(-7, 0)} <= projections(data, (0, 43)))
                self.assertTrue({(81, y) for y in range(80, 87)} <= projections(data, (0, 41)))
                ends = {(x, 0) for x in (*range(-7, 0), *range(8, 15))}
                self.assertFalse(ends & projections(data, (93, 97)))
