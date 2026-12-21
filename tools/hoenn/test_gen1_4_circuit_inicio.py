"""Apartamento por origem, orlas sem novas colisões e pescadores em terra."""

from csv import DictReader
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "mods/hoenn/gen1-4-circuit-inicio"
build = run_path(str(LAYER / "montar.py"))
from campanha import Campaign
from mapa import pointer
from contornos import patches, prepare
from terreno import grid, GRASS
from pescadores import DIRECTIONS, SITES
from fauna import rules


class Circuit(TestCase):
    def test_campaign(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                before, game = Campaign(base), Campaign(rom)
                self.assertEqual(rom[0x154C630:0x154C900], base[0x154C630:0x154C900])
                self.home(base, rom, before, game)
                self.islands(base, rom, before, game)
                self.fishing(rom, before, game)

    def home(self, base, rom, before, game):
        for src, ref in [(0x89FE4C, 0x171E94), (0x8A9E7C, 0x174B28)]:
            dst = pointer(rom, ref)
            self.assertEqual(rom[dst : dst + 31 * 12], base[src : src + 31 * 12])
        self.assertEqual(
            unpack_from("<4H", rom, pointer(rom, 0x174B28) + 31 * 12),
            (0x6068, 0x606C, 0x606D, 43),
        )
        for i in range(98, 108):
            self.assertEqual(before.map((96, i)), game.map((96, i)))
            self.assertEqual(grid(before, (96, i)), grid(game, (96, i)))
        for key, targets in [(108, [(103, "1"), (109, "0")]), (109, [(104, "1")])]:
            warps = game.map((96, key))["warp_events"]
            self.assertEqual(
                [(w["dest_map"], w["dest_warp_id"]) for w in warps],
                [(game.ids[96, k], index) for k, index in targets],
            )
        flat = grid(game, (96, 104))
        for x in range(3):
            for y in range(2):
                flat[x + 11, y] = flat[x, y]
        self.assertEqual(flat, grid(game, (96, 108)))

    def islands(self, base, rom, before, game):
        areas = patches()
        changes = prepare(before, bytearray(base))
        self.assertEqual(set(changes), set(areas))
        self.assertEqual(sum(map(len, areas.values())), 1210)
        self.assertEqual(sum(map(len, changes.values())), 1888)

        def attr(campaign, k, value):
            lid = campaign.lids[k]
            mid = value & 1023
            bank = campaign.resources[campaign.banks[lid, int(mid >= 512)][9:]]
            return unpack_from("<I", bank[2], (mid % 512) * 4)[0]

        for k, rows in changes.items():
            origin = grid(before, k)
            for x, y, a, b in rows:
                self.assertEqual(a, origin[x, y])
                self.assertEqual(a >> 10, b >> 10)
                # A faixa sul 0x31E6 usava MB_NORMAL. A nova orla
                # é areia (MB_SAND), como os outros sete contornos.
                expected = 33 if a == 0x31E6 else attr(before, k, a)
                self.assertEqual(expected, attr(game, k, b), (k, x, y))
                origin[x, y] = b
            self.assertEqual(origin, grid(game, k))
            self.assertTrue(all(origin[p] == GRASS for p in areas[k]))
            self.assertEqual(before.map(k)["connections"], game.map(k)["connections"])

        def pools(data):
            return list(rules["rows"](data, rules["POOLS"], rules["POOL"]))

        self.assertEqual(pools(base), pools(rom))

    def fishing(self, rom, before, game):
        path = LAYER.parent / "gen1-4-ilhotas-surf/ilhas.tsv"
        with path.open() as f:
            large = {
                tuple(map(int, r["mapa"].split(".")))
                for r in DictReader(f, delimiter="\t")
                if int(r["interior"]) > 180
            }
        self.assertEqual({k for k, *_ in SITES}, large)
        for i, (k, x, y, direction, *_) in enumerate(SITES):
            old = before.map(k)["object_events"]
            current = game.map(k)["object_events"]
            self.assertEqual(current[:-1], old)
            event = current[-1]
            self.assertEqual(
                (event["trainer_type"], event["graphics_id"], event["elevation"]),
                ("TRAINER_TYPE_1", "OBJ_EVENT_GFX_50", 3),
            )
            self.assertEqual((event["x"], event["y"]), (x, y))
            script = int(event["script"].split("_")[-1], 16) - 0x8000000
            self.assertEqual(unpack_from("<H", rom, script + 3)[0], 1967 + i)
            dx, dy = DIRECTIONS[direction]
            cells = grid(game, k)
            for d in range(4):
                self.assertEqual(cells[x + d * dx, y + d * dy], 0x3115)
