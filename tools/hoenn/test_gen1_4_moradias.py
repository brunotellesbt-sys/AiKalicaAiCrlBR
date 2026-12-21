"""Topologia, moradores, ROMs reversíveis e contraprovas no emulador."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-moradias"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, terrain
from moradores import LEADERS, OPPONENTS, WON
from portas_residenciais import PORTAS


def grid(game, k):
    w, h, raw, *_ = terrain(game.data, game.layouts[game.lids[k]])
    return [unpack_from(f"<{w}H", raw, y * 2 * w) for y in range(h)]


def paths(m, start, allow_water=False):
    todo = [start]
    seen = set()
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= y < len(m) and 0 <= x < len(m[0])):
            continue
        v = m[y][x]
        if v & 0xC00 or (not allow_water and v >> 12 == 1):
            continue
        seen.add((x, y))
        todo.extend([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)])
    return seen


class Moradias(TestCase):
    def test_world(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, MOD.name)
            source = build["parent"](rom, ed)
            self.assertEqual(build["install"](source, ed), rom)
            old, game = Campaign(source), Campaign(rom)
            self.assertEqual(game.resources, old.resources)
            keys = {v: k for k, v in game.ids.items()}
            added = set(game.names) - set(old.names)
            self.assertEqual(added, {(96, n) for n in range(14, 95)})
            self.assertEqual(old.map((96, 13)), game.map((96, 13)))
            self.assertEqual(old.map((37, 0))["warp_events"], game.map((37, 0))["warp_events"])
            sections, count = unpack_from("<II", rom, 0x89F928)
            self.assertEqual(count, 95)
            for number in range(13, count):
                self.assertEqual(
                    unpack_from("<H", rom, sections - 0x08000000 + 2 * number)[0],
                    rom[game.headers[96, number] + 20],
                )
            for lid, name, changes in build["changes"](old):
                k = next(k for k, v in game.names.items() if v == name)
                before = grid(old, k)
                after = grid(game, k)
                actual = [
                    (x, y, before[y][x], z)
                    for y, row in enumerate(after)
                    for x, z in enumerate(row)
                    if z != before[y][x]
                ]
                self.assertEqual(changes, actual)
                a, b = old.map(k), game.map(k)
                for kind in (
                    "connections",
                    "object_events",
                    "bg_events",
                    "coord_events",
                ):
                    self.assertEqual(a[kind], b[kind])
                n = len(a["warp_events"])
                self.assertEqual(a["warp_events"], b["warp_events"][:n])
                self.assertEqual(len(b["warp_events"]), n + len(PORTAS[lid]))
                gym = next(
                    w
                    for w in a["warp_events"]
                    if "Gym" in game.names[keys[w["dest_map"]]]
                )
                origin = gym["x"], gym["y"] + 1
                was = paths(before, origin, lid == 8)
                now = paths(after, origin, lid == 8)
                for w in a["warp_events"]:
                    p = w["x"], w["y"] + 1
                    if p in was:
                        self.assertIn(p, now, (name, p))
                for j, (x, y, floors) in enumerate(PORTAS[lid]):
                    p = x, y + 1
                    self.assertIn(p, now, (name, p))
                    gate = b["warp_events"][n + j]
                    self.assertEqual((gate["x"], gate["y"]), (x, y))
                    first = keys[gate["dest_map"]]
                    rooms = set()
                    todo = [first]
                    while todo:
                        room = todo.pop()
                        if room in rooms:
                            continue
                        rooms.add(room)
                        added.remove(room)
                        m = game.map(room)
                        self.assertTrue(m["object_events"])
                        self.assertEqual(
                            m["region_map_section"], b["region_map_section"]
                        )
                        for w in m["warp_events"]:
                            z = keys[w["dest_map"]]
                            reverse = game.map(z)["warp_events"][int(w["dest_warp_id"])]
                            self.assertEqual(keys[reverse["dest_map"]], room)
                            if z == k:
                                self.assertEqual(int(w["dest_warp_id"]), n + j)
                            else:
                                todo.append(z)
                    self.assertEqual(len(rooms), floors, (lid, x, y))
            self.assertFalse(added)

    def test_gyms(self):
        homes = json.loads((MOD / "enderecos.json").read_bytes())
        self.assertEqual(len({tuple(h["home"]) for h in homes}), 24)
        for ed in ("Normal", "Hard"):
            game = Campaign(rom_at_layer(ROOT, ed, MOD.name))
            for i, h in enumerate(homes):
                self.assertEqual((h["won"], h["opponent"]), (WON[i], OPPONENTS[i]))
                k, t = tuple(h["gym"]), tuple(h["home"])
                front = next(
                    w
                    for w in game.map(tuple(h["town"]))["warp_events"]
                    if (w["x"], w["y"]) == tuple(h["door"])
                )
                self.assertEqual(front["dest_map"], game.ids[t])
                house = game.map(t)
                faces = {o["journey_local_id"]: o for o in house["object_events"]}
                gym = {o["journey_local_id"]: o for o in game.map(k)["object_events"]}
                for j, local in enumerate([LEADERS[i], 9] if i == 6 else [LEADERS[i]]):
                    npc = faces[h["leader"] + j]
                    self.assertEqual(npc["graphics_id"], gym[local]["graphics_id"])
                    self.assertEqual(npc["flag"], "FLAG_28")
                    self.assertNotEqual(npc["script"], gym[local]["script"])
                seats = [(o["x"], o["y"]) for o in faces.values()]
                self.assertEqual(len(seats), len(set(seats)), h["name"])
                self.assertEqual(max(faces), h["leader"] + 1 + (i == 6))
                self.assertEqual(faces[max(faces)]["flag"], "FLAG_0")

    def test_evidence(self):
        totals = {
            "portas": 94,
            "escadas": 68,
            "moradores": 100,
            "lideres": 120,
            "erika": 2,
            "gemeos": 1,
            "retomada": 6,
        }
        for ed in ("Normal", "Hard"):
            digest = sha256(rom_at_layer(ROOT, ed, MOD.name)).hexdigest()
            for mode, count in totals.items():
                with ZipFile(MOD / "provas" / ed / (mode + ".zip")) as z:
                    evidence = json.loads(z.read("resultado.json"))
                    self.assertEqual(evidence["rom"], digest)
                    self.assertEqual(len(evidence["cases"]), count)
                    if mode == "erika":
                        self.assertEqual(
                            sha256(z.read("em-casa.sav")).hexdigest(),
                            evidence["continue"],
                        )
