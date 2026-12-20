"""Bordas navegáveis, faróis e saves anteriores ao fechamento de Vermilion."""

from hashlib import sha256
import json
from struct import unpack_from
from unittest import TestCase
from PIL import Image
from gen1_4_downloads import rom_at_layer
from test_gen1_4_saida_104 import BUILD, PACK, ROOT
from campanha import Campaign
from water_path_saves import FLAGS, PAYLOAD, slots

PROOF = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion"
REEF = 0x1643
CASES = {
    "mata": ([0x600C, 23, 75, 8], "DDDDDUUUUUUUULLRRDDD", []),
    "diagonal": ([0x600C, 31, 62, 8], "RRURRLDL", [1, 4]),
    "areia": ([0x600C, 28, 58, 1], "LLRRR", [4]),
    "farol": ([0x2505, 19, 32, 8], "DUD", [0]),
    "antigo": ([0x2505, 19, 33, 8], "DUD", [0]),
    "sul": ([0x2505, 34, 38, 8], "DUD", [0]),
}


def grid(game, lid):
    desc, raw, *_ = game.layout(lid)
    w = desc["width"]
    return [unpack_from(f"<{w}H", raw, i) for i in range(0, len(raw), 2 * w)]


class Recifes(TestCase):
    def test_both_banks_close_without_narrowing_the_channel(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, PACK.name)
            old, game = Campaign(BUILD["parent"](raw, ed)), Campaign(raw)
            for map_id in ((37, 5), (96, 12)):
                self.assertEqual(old.map(map_id), game.map(map_id))
            before, after = grid(old, 1837), grid(game, 1837)
            # Test the navigable mask independently from the coast generator.
            for a, b in zip(before, after):
                self.assertEqual([t & 0xC00 for t in a], [t & 0xC00 for t in b])
            old_edges = [
                {x for x, v in enumerate(row) if v == REEF} for row in before[:73]
            ]
            self.assertTrue(
                any(a.isdisjoint(b) for a, b in zip(old_edges, old_edges[1:]))
            )
            prev = None
            for n, row in enumerate(after[:72]):
                stones = {x for x, t in enumerate(row) if t == REEF}
                lo, hi = min(old_edges[n]), max(old_edges[n])
                self.assertTrue(old_edges[n] <= stones)
                self.assertFalse(stones.intersection(range(lo + 1, hi)))
                for x in stones - old_edges[n]:
                    self.assertEqual(before[n][x], 0x152B)
                sides = [{x for x in stones if x <= lo}, {x for x in stones if x >= hi}]
                for j, side in enumerate(sides):
                    self.assertEqual(len(side), max(side) - min(side) + 1)
                    if prev:
                        self.assertEqual(len(side & prev[j]), 1, (ed, n, j))
                prev = sides
            for y in (58, 59):
                self.assertEqual(after[y][26:28], (0x3115, 0x3115))
                self.assertNotEqual(before[y][26:28], after[y][26:28])
            for x, y in ((16, 76), (26, 74), (28, 76)):
                self.assertEqual(after[y][x : x + 2], (0x50A, 0x50B))
                self.assertEqual(after[y + 1][x : x + 2], (0x414, 0x415))
            for x, y in ((14, 72), (16, 74), (28, 73)):
                self.assertEqual(
                    after[y][x : x + 2] + after[y + 1][x : x + 2],
                    (0x5CB, 0x5CC, 0x5D3, 0x5D4),
                )

    def test_reef_ends_at_the_lighthouses_and_the_door_is_intact(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, PACK.name)
            old = grid(Campaign(BUILD["parent"](raw, ed)), 486)
            new = grid(Campaign(raw), 486)
            self.assertEqual(new[:33], old[:33])
            self.assertEqual(new[33], (REEF,) * 20 + old[33][20:27] + (REEF,) * 21)
            self.assertNotEqual(new[33], old[33])
            self.assertIn(REEF, old[39])
            for y in range(34, 40):
                self.assertNotIn(REEF, new[y])
                for x, t in enumerate(new[y]):
                    if 20 <= x <= 26 and y <= 37:
                        self.assertEqual(t & ~0x400, old[y][x] & ~0x400)
                        if 22 <= x <= 24:
                            self.assertEqual(t, old[y][x])
                    else:
                        self.assertEqual(t, 0x152B)
            for x in [*range(7, 20), *range(27, 33), *range(37, 41)]:
                self.assertEqual(new[32][x], 0x112B)

    def test_cold_continue_and_collision_at_the_actual_photo_positions(self):
        for ed in ("Normal", "Hard"):
            directory = PROOF / ed
            raw = rom_at_layer(ROOT, ed, PACK.name)
            logs = []
            for phase, rom in (("antes", BUILD["parent"](raw, ed)), ("depois", raw)):
                log = json.loads((directory / f"{phase}.json").read_bytes())
                self.assertEqual(log["rom"], sha256(rom).hexdigest())
                self.assertEqual(set(log["cases"]), set(CASES))
                logs.append(log["cases"])
            before, after = logs
            self.assertEqual(before["farol"]["steps"][0][2], CASES["antigo"][0])
            for case, (origin, path, bumps) in CASES.items():
                with self.subTest(case=case, edition=ed):
                    target = {
                        "antigo": [0x2505, 19, 32, 8],
                        "sul": [0x2505, 37, 32, 8],
                    }.get(case, origin)
                    saved = []
                    for record, label, where in (
                        (before[case], "antes", origin),
                        (after[case], "retorno", target),
                    ):
                        self.assertEqual(record["start"], origin)
                        battery = (directory / f"{case}-{label}.sav").read_bytes()
                        self.assertEqual(len(battery), 131072)
                        digest = sha256(battery).hexdigest()
                        self.assertEqual(record["saves"][label], [where, digest])
                        if label == "antes":
                            self.assertEqual(after[case]["old_save"], digest)
                        saved.append(slots(battery))
                        key, x, y, mode = where
                        self.assertEqual(
                            unpack_from("<HHBB", saved[-1][1][1], PAYLOAD),
                            (x, y, *divmod(key, 256)),
                        )
                        self.assertEqual(record["screens"][f"{case}-{label}"][0], where)
                        for name, (state, h) in record["screens"].items():
                            png = directory / (name + ".png")
                            self.assertEqual(sha256(png.read_bytes()).hexdigest(), h)
                            with Image.open(png) as im:
                                self.assertEqual(im.size, (240, 160))
                                im.verify()
                    self.assertEqual(saved[0][1], saved[1][0])
                    prior, current = [pair[1][1][PAYLOAD:] for pair in saved]
                    self.assertEqual(prior[0x234], 6)
                    self.assertEqual(current[0x234:0x490], prior[0x234:0x490])
                    self.assertEqual(current[FLAGS], prior[FLAGS])
                    self.assertEqual(
                        unpack_from("<HH", current, 0x1600),
                        (target[1] + 7, target[2] + 7),
                    )
                    self.assertEqual(
                        (current[0x15F5], current[0x15FB] & 15),
                        (243, 3) if case == "areia" else (245, 1),
                    )
                    self.assertEqual(
                        after[case]["screens"][case + "-depois"][0], target
                    )
                    steps = after[case]["steps"]
                    self.assertEqual("".join(s[1] for s in steps), path)
                    self.assertEqual([i for i, s in enumerate(steps) if s[3]], bumps)
                    loc = target
                    for start, d, end, wall in steps:
                        self.assertEqual(start, loc)
                        dx, dy = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}[
                            d
                        ]
                        key, x, y, mode = loc
                        dest = [key, x + dx, y + dy, mode]
                        if dest == [0x600C, 23, 80, 8]:
                            dest = [0x2524, 55, 0, 8]
                        if dest == [0x2524, 55, -1, 8]:
                            dest = [0x600C, 23, 79, 8]
                        self.assertEqual(end, loc if wall else dest)
                        loc = end
                    self.assertEqual(loc, target)

    def test_reef_pixels_in_the_bend_and_beside_the_lighthouse(self):
        # #307 and the final pair were captured at different in-game times.
        # Pin both RGB palettes. The intact stone at (9, 4) must match the
        # original in all 48 positions, including shading, before checking
        # new stones. Water animation is outside these five colors.
        before_to_after = {
            (90, 99, 140): (99, 107, 140),
            (33, 33, 66): (33, 33, 66),
            (74, 82, 123): (82, 82, 123),
            (49, 49, 74): (57, 49, 74),
            (99, 107, 156): (115, 115, 156),
        }
        colors = set(before_to_after) | set(before_to_after.values())
        for ed in ("Normal", "Hard"):

            def rock(name, x, y):
                with Image.open(PROOF / ed / (name + ".png")) as img:
                    tile = img.convert("RGB").crop(
                        (16 * x, 16 * y + 8, 16 * x + 16, 16 * y + 24)
                    )
                    return {
                        (i, j): tile.getpixel((i, j))
                        for j in range(16)
                        for i in range(16)
                        if tile.getpixel((i, j)) in colors
                    }

            # Use an intact rock visible on #307 as the reference.
            original = rock("diagonal-antes", 9, 4)
            self.assertEqual(len(original), 48)
            self.assertEqual(set(original.values()), set(before_to_after))
            reference = {p: before_to_after[rgb] for p, rgb in original.items()}
            self.assertFalse(rock("diagonal-antes", 10, 4))
            for x, y in ((9, 4), (10, 4), (10, 3)):
                self.assertEqual(rock("diagonal-depois", x, y), reference)
            for x in range(7):
                self.assertFalse(rock("farol-antes", x, 5))
                for name in ("farol-depois", "antigo-depois", "sul-depois"):
                    self.assertEqual(rock(name, x, 5), reference)
            # The Surf sprite covers part of the last rock by the west tower.
            last = rock("farol-depois", 7, 5)
            self.assertEqual(len(last), 40)
            self.assertLess(last.items(), reference.items())
