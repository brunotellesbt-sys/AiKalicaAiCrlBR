"""Conferir a partida nova e as indicações de AREA nas duas camadas após #398."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys
from unittest import TestCase
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/stability"))
from gen1_4_downloads import rom_at_layer
from habitats_385 import Campaign, survey, numbers, tables
from area_385 import DIVE, SURF, ACCESS

PROOF = ROOT / "Aqui/estabilidade-b/inicio-cinnabar"
HOME = run_path(str(ROOT / "mods/hoenn/gen1-4-inicio-cinnabar/montar.py"))
AREA = run_path(str(ROOT / "mods/hoenn/gen1-4-area-385/montar.py"))


class Cinnabar(TestCase):
    def test_pair(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / f"{ed}.zip") as z:
                rom = rom_at_layer(ROOT, ed, "gen1-4-inicio-cinnabar")
                middle = HOME["parent"](rom, ed)
                base = AREA["parent"](middle, ed)
                for layer, old, new in ((HOME, middle, rom), (AREA, base, middle)):
                    self.assertEqual(layer["patch"](old), new)
                    self.assertEqual(layer["install"](old, ed), new)
                self.check_home(rom, base, z)
                self.check_area(rom, base, z)

    def check_home(self, rom, base, z):
        before, game = Campaign(base), Campaign(rom)
        self.assertEqual(
            set(game.headers) - set(before.headers), {(96, 110), (96, 111)}
        )
        for key in ((37, 8), (96, 53), (96, 108), (96, 109), (76, 47)):
            self.assertEqual(game.map(key), before.map(key))
        self.assertEqual(game.layout(489), before.layout(489))
        old, new = HOME["OLD"], HOME["NEW"]
        self.assertEqual(rom[new : new + 384], base[old : old + 384])
        self.assertEqual(rom[old - 384 : old], base[old - 384 : old])
        self.assertEqual(
            unpack_from("<4H", rom, new + 384), (0x6035, 0x606E, 0x606F, 31)
        )
        self.assertEqual(unpack_from("<5H", rom, old), (0x2508, 12, 5, 13, 5))
        for ref in HOME["REFS"]:
            self.assertEqual(unpack_from("<I", rom, ref)[0], 0x08000000 + new)
        menu, count = unpack_from("<IH", rom, 0x108A23C)
        self.assertEqual(count, 12)
        menu -= 0x08000000
        for i, text in enumerate(("Circuit", "Cinnabar", "Back"), 9):
            ptr = unpack_from("<I", rom, menu + i * 8)[0] - 0x08000000
            self.assertEqual(rom[ptr : rom.index(255, ptr)], HOME["encode"](text))
        living = game.map((96, 110))
        self.assertEqual(
            [w["dest_warp_id"] for w in living["warp_events"]], ["6", "6", "0", "6"]
        )
        for key in ("script", "flag", "graphics_id"):
            self.assertEqual(
                [e[key] for e in living["object_events"][4:]],
                [e[key] for e in before.map((96, 53))["object_events"]],
            )
        self.assertEqual(
            game.map((96, 111))["warp_events"][0]["dest_map"], game.ids[96, 53]
        )
        log = json.loads(z.read("partida.json"))
        self.assertEqual(log["rom"], sha256(rom).hexdigest())
        self.assertEqual(log["save"], sha256(z.read("new.sav")).hexdigest())
        for tag, pos in {
            "quarto": [96, 111, 6, 6],
            "block": [96, 53, 5, 7],
            "oak": [96, 53, 4, 5],
            "out": [37, 8, 14, 5],
            "reopen": [96, 53, 4, 8],
            "lavender": [76, 45, 16, 13],
        }.items():
            self.assertEqual(log[tag], dict(map_xy=pos, home=33))
        self.assertTrue({"0x2c6", "0x2c3"} <= set(log["itens"]))

    def check_area(self, rom, base, z):
        plan = survey(rom)
        old = Counter(AREA["POINT"].iter_unpack(base[AREA["AREA"]]))
        new = Counter(AREA["POINT"].iter_unpack(rom[AREA["AREA"]]))
        removed = list((old - new).elements())
        self.assertEqual(len(removed), 56)
        self.assertEqual(len({r[0] for r in removed}), 46)
        self.assertEqual(new - old, Counter((*row[:-1], 9) for row in removed))
        self.assertTrue(all(row[4:] == (0, 4) for row in removed))
        self.assertEqual([m for n, m, *_ in plan["markers"] if n == 284], [18])
        report = json.loads(z.read("habitats.json"))
        proof = json.loads(z.read("margens.json"))
        for log in (report, proof):
            self.assertEqual(log["rom"], sha256(rom).hexdigest())
        counts = Counter(x[0] for x in plan["markers"])
        self.assertEqual(report["area_counts"], [counts[i] for i in range(1, 494)])
        self.assertEqual(sum(counts.values()), 2318)
        for name, text in tables(plan, report).items():
            self.assertEqual(text, z.read(name).decode())
        found = set()
        self.assertEqual(len(proof["lanes"]), len(DIVE) + len(SURF) + len(ACCESS))
        for mid, rows, rolls in proof["lanes"]:
            self.assertEqual(rows[0][0], rows[-1][0])
            self.assertNotEqual(rows[0][0], rows[1][0])
            # Ignorar o estado transitório de entrada. O modo deve persistir.
            mode = 16 if mid in {lane[0] for lane in DIVE} else 8
            self.assertEqual([avatar & 0x18 for _, avatar in rows], [mode] * 3)
            for n, method, phase, attempt in rolls:
                self.assertIn(phase, plan["phases"](mid, method)[n])
                found.add((n, numbers(mid)))
        self.assertEqual((len(plan["review"]), len(found)), (63, 61))
        self.assertEqual(found, {(n, key) for n, key, *_ in plan["review"]})
        self.assertEqual(proof["navel"], [[[36, 0, x, 16]] * 3 for x in (8, 10)])
