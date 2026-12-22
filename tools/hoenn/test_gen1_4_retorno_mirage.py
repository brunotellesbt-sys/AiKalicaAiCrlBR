"""Retorno da Rota 90 e isolamento das tabelas de falas das duas edições."""
from pathlib import Path
from runpy import run_path
from struct import unpack, unpack_from
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-retorno-mirage"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
from mapa import pointer

build = run_path(str(MOD / "montar.py"))


def rows(game, key):
    info, data, _, _ = game.layout(game.lids[key])
    width = info["width"]
    values = unpack(f"<{len(data) // 2}H", data)
    return [values[x:x + width] for x in range(0, len(values), width)]


class RetornoMirage(TestCase):
    def test_both_editions(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
                old = build["parent"](data, ed)
                self.assertEqual(build["install"](old, ed), data)
                game = Campaign(data)
                self.assertEqual(len(data), len(old))
                self.assertEqual(data[0x122C000:0x125C000], old[0x122C000:0x125C000])
                self.assertEqual(data[0x233A3C:0x233A40], bytes.fromhex("00207047"))
                self.assertEqual(data[0x2339C0:0x2339CE],
                                 bytes.fromhex("1b4800230068cd22920083507047"))
                self.check_routes(game)

                atlas = pointer(data, 0x150060)
                self.assertEqual(atlas, pointer(data, 0x1A594C))
                self.assertEqual(atlas, pointer(data, 0x17B174))
                spans = [unpack_from("<HhhBB", data, at)
                         for at in range(atlas, atlas + 533 * 8, 8)]
                self.assertEqual([row for row in spans if row[0] == 0x5E19],
                                 [(0x5E19, 1024, 769, 8, 23)])

    def check_routes(self, game):
        north, turn, west, route = (build[k] for k in ("NORTH", "TURN", "WEST", "ROUTE"))
        sea, reef = 0x1170, 0x15F9

        def offset(a, direction, b):
            links = game.map(a)["connections"]
            match, = [row for row in links
                      if row["map"] == game.ids[b] and row["direction"] == direction]
            return match["offset"]

        for a, b, shift in [(route, north, 24), (turn, north, -15), (west, turn, 10)]:
            self.assertEqual(offset(a, "right", b), shift)
            self.assertEqual(offset(b, "left", a), -shift)
        n, t, w, r = (rows(game, k) for k in (north, turn, west, route))
        self.assertEqual(len(n), 23)
        self.assertEqual(n[-1], (reef,) * 8)
        self.assertTrue(all(row[-1] == reef for row in n))
        self.assertEqual([y for y, row in enumerate(n) if row[0] == sea],
                         [*range(7, 13), *range(16, 22)])
        self.assertEqual([y for y, row in enumerate(r) if row[-1] == sea],
                         list(range(24, 39)))
        self.assertEqual(r[39][-1], reef)
        # Nenhum ponto de passagem pode ser disputado por duas conexões.
        for y, row in enumerate(n):
            if row[0] == sea:
                self.assertEqual(int(y + 24 < len(r)) + int(0 <= y - 15 < len(t)), 1)
        for i in range(8):
            edge = reef if i in (0, 7) else sea
            self.assertEqual((n[15 + i][0], t[i][0], w[10 + i][-1]), (edge,) * 3)
            self.assertEqual(n[6 + i][0], edge)
            self.assertEqual(r[30 + i][-1], sea)
