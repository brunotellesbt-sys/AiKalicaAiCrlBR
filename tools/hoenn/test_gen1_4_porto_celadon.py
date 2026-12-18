"""Proteger a ponte, a casa e os dois braços do canal nas ROMs Gen 1–4."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-porto-celadon"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/porto-celadon"
M = run_path(str(PACK / "montar.py"))
F = M["F"]
META = json.loads((PACK / "manifest.json").read_bytes())
REEF = 0x1643


def grid(data, key):
    ptr = M["pointer"]
    layout = ptr(data, M["map_header"](data, key))
    w, h = unpack_from("<II", data, layout)
    cells = ptr(data, layout + 12)
    return [list(unpack_from(f"<{w}H", data, cells + 2 * w * y)) for y in range(h)]


class Porto(TestCase):
    def test_two_editions_and_porymap(self):
        with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as project:
            for ed in META:
                rom = rom_at_layer(ROOT, ed, PACK.name)
                original = M["parent"](rom, ed)
                self.assertEqual(M["install"](original, ed), rom)
                self.assertEqual(
                    M["atlas"](rom).tobytes(), Image.open(PACK / "mapa.png").convert("RGB").tobytes()
                )
                for key, lid, plan in [
                    (0x2506, 487, "celadon"),
                    (0x2505, 486, "vermilion"),
                    (0x6009, 1836, "channel"),
                ]:
                    if lid == 1836:
                        expected = F[plan]()
                    else:
                        expected = grid(original, key)
                        F[plan](expected)
                    self.assertEqual(grid(rom, key), expected)
                    layer = project.read(f"data/layouts/J{lid}/map.bin")
                    for y, row in enumerate(expected):
                        self.assertEqual(
                            tuple(row), unpack_from(f"<{len(row)}H", layer, 2 * y * len(row))
                        )

    def test_pier_and_harbor(self):
        g = F["channel"]()
        self.assertEqual(
            [row[19:26] for row in g[7:13]],
            [[v | (0x3000 if v == F["DOOR"] else 0x400) for v in line] for line in F["HOUSE"]],
        )
        self.assertEqual(g[12][22], 0x3000 | F["DOOR"])
        self.assertEqual(
            [
                (x, y)
                for y, row in enumerate(g)
                for x, b in enumerate(row)
                if 0x1BD <= (b & 1023) <= 0x1BF
            ],
            [(21, 15), (22, 15), (23, 15)],
        )
        for y in (13, 14):
            self.assertTrue(all(b == 0x3115 for b in g[y][9:29]))
        for y in range(16, 21):
            self.assertEqual(g[y][21:24], [0x31C5, 0x31C6, 0x31C7])
        lamp = [
            (x, y) for y, row in enumerate(g) for x, b in enumerate(row) if 0x282 <= (b & 1023) <= 0x287
        ]
        self.assertEqual(lamp, [(x, y) for y in (18, 19, 20) for x in (24, 25)])
        with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as z:
            channel, room = [
                json.loads(z.read(f"data/maps/JourneyCeladon{k}/map.json"))
                for k in ("Channel", "Harbor")
            ]
            self.assertEqual(len(channel["object_events"]), 4)
            self.assertEqual(channel["warp_events"][0]["dest_map"], room["id"])
            self.assertEqual([i["dest_map"] for i in room["warp_events"]], [channel["id"]] * 2)
            self.assertEqual(
                {(c["direction"], c["offset"]) for c in channel["connections"]},
                {("up", -32), ("right", 40)},
            )

    def test_reefs_and_trees(self):
        g = F["channel"]()
        expected = (
            {(7, y) for y in range(14, 67)}
            | {(30, y) for y in range(14, 56)}
            | {(x, 55) for x in range(30, 52)}
            | {(x, 66) for x in range(7, 52)}
        )
        self.assertEqual(
            {(x, y) for y, row in enumerate(g) for x, t in enumerate(row) if t == REEF}, expected
        )
        for y in range(56, 66):
            self.assertEqual(g[y][51], 0x112B)
        v = grid(rom_at_layer(ROOT, "Normal", PACK.name), 0x2505)
        self.assertEqual([y for y, row in enumerate(v) if row[0] != REEF], list(range(16, 26)))
        self.assertEqual(v[39], [REEF] * 48)
        self.assertEqual(v[3][8:10], [0x12A0, 0x12A1])
        family = [0x1CB, 0x1CC, 0x1D3, 0x1D4]
        for area in (g, v):
            for y, row in enumerate(area):
                for x, b in enumerate(row):
                    m = b & 1023
                    self.assertNotIn(m, (0x110, 0x111, 0x118, 0x119))
                    if m in family:
                        k = family.index(m)
                        u, t = x - k % 2, y - k // 2
                        self.assertEqual(
                            [area[t + i // 2][u + i % 2] & 1023 for i in range(4)], family, (x, y)
                        )
        for y, row in enumerate(g):
            for x, b in enumerate(row):
                if b in (0x41C, 0x41E, 0x3280):
                    self.assertEqual(row[x + 1], b + 1, (x, y))
                if b in (0x41D, 0x41F, 0x3281):
                    self.assertEqual(row[x - 1], b - 1, (x, y))
        for x, y in [(22, 25), (24, 25), (13, 42)]:
            self.assertEqual(g[y][x : x + 2], [0x3280, 0x3281])
            self.assertEqual(g[y + 1][x : x + 2], [0x41E, 0x41F])
            self.assertIn(g[y + 2][x], (0x424, 0x426))
            self.assertIn(g[y + 2][x + 1], (0x425, 0x427))

    def test_batteries_and_walk(self):
        with ZipFile(PROOF / "mgba.zip") as z:
            for ed, row in META.items():
                log = json.loads(z.read(ed + "/viagem.json"))
                self.assertEqual(log["rom"], row["rom_sha256"])
                self.assertEqual([q["treinador"] for q in log["duelos"]], [173, 462, 1448, 1446])
                self.assertTrue(all(q["resultado"] == 1 for q in log["duelos"]))
                self.assertEqual(log["passos"][-1][1:], [0x2506, 46, 36, 1])
                for place in [
                    [0x6009, 22, 20, 1],
                    [0x6009, 22, 21, 8],
                    [0x6009, 19, 26, 1],
                    [0x6009, 16, 43, 1],
                    [0x6009, 38, 60, 1],
                    [0x2505, 8, 20, 1],
                ]:
                    self.assertIn(place, [p[1:] for p in log["passos"]])
                self.assertEqual(len(log["saves"]), 5)
                for name, value in log["saves"].items():
                    self.assertEqual(sha256(z.read(f"{ed}/{name}.sav")).hexdigest(), value)
                for name, value in log["telas"].items():
                    self.assertEqual(sha256(z.read(f"{ed}/{name}.png")).hexdigest(), value)
                cases = json.loads(z.read(ed + "/antigos/antigos.json"))
                self.assertEqual(len(cases), 5)
                for name, case in cases.items():
                    self.assertEqual(
                        sha256(z.read(f"{ed}/antigos/{name}.sav")).hexdigest(), case["save"]
                    )
