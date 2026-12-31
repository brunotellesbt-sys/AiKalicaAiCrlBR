"""Proteger a ponte, a casa e os dois braços do canal nas ROMs Gen 1–4."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign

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
                current = (ROOT / 'roms' / f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
                rom = rom_at_layer(ROOT, ed, PACK.name)
                original = M["parent"](rom, ed)
                self.assertEqual(M["install"](original, ed), rom)
                self.assertEqual(
                    M["atlas"](rom).tobytes(),
                    Image.open(PACK / "mapa.png").convert("RGB").tobytes(),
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
                    # O ZIP acompanha as ROMs atuais. A grade do #282 é verificada acima.
                    for y, row in enumerate(grid(current, key)):
                        self.assertEqual(
                            tuple(row),
                            unpack_from(f"<{len(row)}H", layer, 2 * y * len(row)),
                        )

    def test_pier_and_harbor(self):
        g = F["channel"]()
        self.assertEqual(
            [row[19:26] for row in g[9:15]],
            [
                [v | (0x3000 if v == F["DOOR"] else 0x400) for v in line]
                for line in F["HOUSE"]
            ],
        )
        self.assertEqual(g[14][22], 0x3000 | F["DOOR"])
        self.assertEqual(
            [
                (x, y)
                for y, row in enumerate(g)
                for x, b in enumerate(row)
                if 0x1BD <= (b & 1023) <= 0x1BF
            ],
            [(21, 15), (22, 15), (23, 15)],
        )
        self.assertTrue(all(not (b & 0xC00) for b in g[15][8:30]))
        for x, y, blocks in [(19, 19, F["BOAT"]), (24, 16, F["BOULDER"])]:
            self.assertEqual(tuple(g[y + k // 2][x + k % 2] for k in range(4)), blocks)
            self.assertTrue(all(b & 0x400 for b in blocks))
        self.assertTrue(all(g[y][x] & 0x400 for x in (24, 25) for y in range(16, 21)))
        self.assertEqual(sum(b in F["BOAT"] for row in g for b in row), 4)
        for y in range(16, 21):
            self.assertEqual(g[y][21:24], [0x31C5, 0x31C6, 0x31C7])
        lamp = [
            (x, y)
            for y, row in enumerate(g)
            for x, b in enumerate(row)
            if 0x282 <= (b & 1023) <= 0x287
        ]
        self.assertEqual(lamp, [(x, y) for y in (18, 19, 20) for x in (24, 25)])
        with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as z:
            channel, room = [
                json.loads(z.read(f"data/maps/JourneyCeladon{k}/map.json"))
                for k in ("Channel", "Harbor")
            ]
            # IDs locais 1–4 originais e 5–8 das ilhotas. A visão mudou no #380.
            swimmers = channel["object_events"]
            self.assertEqual(
                [(e["journey_local_id"], e["x"], e["y"], e["movement_type"],
                  int(e["trainer_sight_or_berry_tree_id"])) for e in swimmers],
                [(1, 11, 24, "MOVEMENT_TYPE_10", 7), (2, 21, 35, "MOVEMENT_TYPE_9", 4),
                 (3, 15, 51, "MOVEMENT_TYPE_10", 3), (4, 42, 60, "MOVEMENT_TYPE_8", 5),
                 (5, 17, 19, "MOVEMENT_TYPE_8", 4), (6, 28, 32, "MOVEMENT_TYPE_8", 5),
                 (7, 25, 44, "MOVEMENT_TYPE_8", 4), (8, 22, 62, "MOVEMENT_TYPE_7", 5)],
            )
            self.assertTrue(all(e["trainer_type"] == "TRAINER_TYPE_1" for e in swimmers))
            for ed in ("Normal", "Hard"):
                with self.subTest(edition=ed):
                    data = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                    game = Campaign(data)
                    self.assertEqual(game.map((96, 9))["object_events"], swimmers)
            self.assertEqual(
                [npc["graphics_id"] for npc in room["object_events"]],
                ["OBJ_EVENT_GFX_49"],
            )
            door = channel["warp_events"][0]
            self.assertEqual((door["x"], door["y"]), (22, 14))
            self.assertEqual(channel["warp_events"][0]["dest_map"], room["id"])
            self.assertEqual(
                [i["dest_map"] for i in room["warp_events"]], [channel["id"]] * 2
            )
            self.assertEqual(
                {(c["direction"], c["offset"]) for c in channel["connections"]},
                {("up", -32), ("right", 40), ("down", -48)},
            )

    def test_world_ticket_and_returns(self):
        ptr = M["pointer"]
        for ed in META:
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            room = M["map_header"](rom, 0x600A)
            actor = ptr(rom, ptr(rom, room + 4) + 4)
            script = ptr(rom, actor + 16)
            self.assertEqual(
                rom[script : script + 10],
                b"\x16\x08\x80\x16\x00" + base[0x3E5126:0x3E512B],
            )
            # Para cada origem, incluir Celadon antes de BACK sem deslocar
            # nenhuma opção existente. A lista da própria cidade a omite.
            start = 0x3E31E3 - 21 * 11
            arrivals = set()
            for i in range(23):
                old = 0x108A344 + 8 * (13 if i == 22 else i)
                case = start + 11 * i if i < 22 else ptr(rom, 0x3E31E3 + 12)
                menu = ptr(rom, case + 7)
                current = 0x108A344 + 8 * (rom[menu + 3] - 0xC3)
                count = base[old + 4]
                size = rom[current + 4]
                a, b = ptr(base, old), ptr(rom, current)
                self.assertEqual(size, count + (i != 22))
                self.assertLessEqual(size, 8)
                self.assertEqual(
                    base[a : a + 8 * (count - 1)], rom[b : b + 8 * (count - 1)]
                )
                self.assertEqual(ptr(rom, b + 8 * (size - 1)), 0x451DAD)
                if i == 22:
                    continue
                label = ptr(rom, b + 8 * (size - 2))
                self.assertEqual(
                    rom[label : label + 13],
                    bytes(0 if c == " " else 187 + ord(c) - 65 for c in "CELADON PORT")
                    + b"\xff",
                )
                tail = ptr(rom, menu + 11 + 11 * (count - 1))
                self.assertEqual(rom[tail + 3], size - 2)
                arrivals.add(ptr(rom, tail + 7))
            self.assertEqual(len(arrivals), 1)
            dest = arrivals.pop()
            self.assertEqual(
                [rom[dest + j] for j in (3, 23, 28, 43, 48)], [22, 96, 10, 16, 13]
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
            {(x, y) for y, row in enumerate(g) for x, t in enumerate(row) if t == REEF},
            expected,
        )
        for y in range(56, 66):
            self.assertEqual(g[y][51], 0x112B)
        v = grid(rom_at_layer(ROOT, "Normal", PACK.name), 0x2505)
        self.assertEqual(
            [y for y, row in enumerate(v) if row[0] != REEF], list(range(16, 26))
        )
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
                            [area[t + i // 2][u + i % 2] & 1023 for i in range(4)],
                            family,
                            (x, y),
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
                self.assertEqual(
                    [q["treinador"] for q in log["duelos"]], [173, 462, 1448, 1446]
                )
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
                    self.assertEqual(
                        sha256(z.read(f"{ed}/{name}.sav")).hexdigest(), value
                    )
                for name, value in log["telas"].items():
                    self.assertEqual(
                        sha256(z.read(f"{ed}/{name}.png")).hexdigest(), value
                    )
                cases = json.loads(z.read(ed + "/antigos/antigos.json"))
                self.assertEqual(len(cases), 9)
                self.assertEqual(
                    log["balsas"], [[mid, 0x600A] for mid in (0x4C29, 0x4C3B, 0x4C33)]
                )
                for place in (
                    "lateral-pedra",
                    "topo-pedra",
                    "lateral-farol",
                    "topo-farol",
                    "topo-barco",
                    "lateral-barco",
                ):
                    self.assertIn(place, log["telas"])
                for name, case in cases.items():
                    self.assertEqual(
                        sha256(z.read(f"{ed}/antigos/{name}.sav")).hexdigest(),
                        case["save"],
                    )
