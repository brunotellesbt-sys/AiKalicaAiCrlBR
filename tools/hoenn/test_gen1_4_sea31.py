"""A saída no Atlas precisa ter água e conexão de volta nas duas ROMs."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack, unpack_from, iter_unpack
from unittest import TestCase
from zipfile import ZipFile
import json
import sys

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "mods/hoenn/gen1-4-sea31"
BUILD = run_path(str(P / "montar.py"))
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, terrain, EVENTS

PORT, SEA = (37, 49), (90, 66)
LINKS = {
    PORT: dict(direction="down", offset=10, map="MAP_JOURNEYATLASSCENE014"),
    SEA: dict(direction="up", offset=-10, map="MAP_THREE_ISLAND_PORT"),
}


def grid(game, key):
    w, h, raw, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return {(i % w, i // w): v for i, v in enumerate(unpack(f"<{w*h}H", raw))}


def background(data):
    n, _, pointer = unpack_from("<III", data, 0x1A47D8)
    start = pointer - 0x8000000
    return {
        (x, y)
        for k, y, left, end in iter_unpack("<HBBB", data[start : start + n * 5])
        if k == 0x5A42
        for x in range(left, end)
    }


class Sea31(TestCase):
    def test_canal(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, P.name)
            base = BUILD["parent"](raw, ed)
            self.assertEqual(BUILD["install"](base, ed), raw)
            new, old = Campaign(raw), Campaign(base)
            for key, link in LINKS.items():
                m = old.map(key)
                m["connections"].append(link)
                self.assertEqual(new.map(key), m)
                events = {(e["x"], e["y"]) for kind in EVENTS for e in m[kind]}
                before = grid(old, key)
                for x, y, a, b in BUILD["cells"]()[key]:
                    self.assertNotIn((x, y), events)
                    self.assertEqual(before[x, y], a)
                    before[x, y] = b
                self.assertEqual(before, grid(new, key))
            port, sea = grid(new, PORT), grid(new, SEA)
            self.assertEqual(
                [x for x, y in port if y == 26 and not port[x, y] & 0xC00], list(range(11, 16))
            )
            for x in range(1, 6):
                self.assertTrue(all(port[x + 10, y] == 0x1273 for y in range(20, 26)))
                self.assertEqual(port[x + 10, 26], 0x112B)
                self.assertTrue(all(sea[x, y] == 0x112B for y in range(18)))
            for x in (0, 6):
                self.assertTrue(all(sea[x, y] == 0x1643 for y in range(17)))
            self.assertTrue(background(raw) <= background(base))
            self.assertFalse(background(raw) & {(x, y) for y in range(17) for x in range(1, 6)})
            self.assertEqual(grid(old, (37, 13)), grid(new, (37, 13)))
            self.assertEqual(old.map((37, 13)), new.map((37, 13)))

    def test_mgba(self):
        manifest = json.loads((P / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with ZipFile(P / "provas" / (ed + ".zip")) as z:
                d = json.loads(z.read("campo.json"))
                self.assertEqual(d["rom"], manifest[ed]["rom_sha256"])
                self.assertEqual(d["origem"], manifest[ed]["parent_sha256"])
                self.assertEqual(d["blocos"], {"37.49": 5, "90.66": 32})
                self.assertEqual(d["buffers"], [0] * 10)
                trip = d["ida_volta"]
                self.assertEqual(trip[0], trip[-1])
                self.assertEqual(trip[0], [37, 49, 13, 17])
                self.assertIn([90, 68, 48, 14], trip)
                self.assertIn([91, 64, 25, 22], trip)
                edges = list(zip(trip, trip[1:]))
                for x in range(11, 16):
                    a, b = [37, 49, x, 26], [90, 66, x - 10, 0]
                    self.assertIn((a, b), edges)
                    self.assertIn((b, a), edges)
                self.assertEqual(
                    [pos for _, pos in d["atlas"]], [[204, y] for y in (51, 54, 56, 59, 60, 64, 51)]
                )
                for key in ("antigo", "canal"):
                    self.assertEqual(sha256(z.read(key + ".sav")).hexdigest(), d["saves"][key])
