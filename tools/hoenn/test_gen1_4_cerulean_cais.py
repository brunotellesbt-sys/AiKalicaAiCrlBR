"""Preservar o desenho do cais e a passagem de Surf à direita do navio."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-cerulean-cais"
PROOF = ROOT / "Aqui/ia6-kanto/cerulean-cais"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign

build = run_path(str(MOD / "montar.py"))


class CeruleanPort(TestCase):
    def test_cais(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                base = build["parent"](rom, edition)
                self.assertEqual(build["install"](base, edition), rom)
                game, old = Campaign(rom), Campaign(base)
                key = build["KEY"]
                previous = old.map(key)
                ship, = (obj for obj in previous["object_events"] if obj["journey_local_id"] == 14)
                ship["movement_type"] = "MOVEMENT_TYPE_10"
                self.assertEqual(game.map(key), previous)

                grid = build["ports"]["grid"]
                w, h, tiles = grid(game, key)
                self.assertEqual((w, h, game.lids[key]), (72, 20, 516))
                before = grid(old, key)[2]
                changes = {(i % w, i // w, a, b) for i, (a, b)
                           in enumerate(zip(before, tiles)) if a != b}
                self.assertEqual(changes, set(build["cells"](old)))
                self.assertEqual(len(changes), 179)
                self.assertFalse(any(0x306 <= (a & 0x3ff) <= 0x31e for _, _, a, _ in changes))

                def at(x, y):
                    return tiles[w*y + x]

                self.assertEqual([at(71, y) for y in range(8)], [0x475]*7 + [0x47d])
                self.assertEqual([at(71, y) for y in range(9, 17)],
                                 [0x1643]*2 + [0x112b]*4 + [0x1643]*2)
                self.assertTrue(all(at(x, 14) == 0x112b for x in range(66, 72)))
                self.assertTrue(all(at(x, y) == 0x152b for x in range(66, 71) for y in range(11, 14)))
                for x in range(41, 71):
                    self.assertEqual(at(x, 18 if 62 <= x <= 69 else 17), 0x1643)
                    self.assertIn(at(x, 19), (0x152a, 0x152b))

                with ZipFile(PROOF / f"{edition}.zip") as z:
                    log = json.loads(z.read("campo.json"))
                    self.assertEqual(log["roms"], [sha256(b).hexdigest() for b in (base, rom)])
                    self.assertEqual(log["proa"], [[71, 11], True, [[344, 10, 4, 68, 13]]])
                    self.assertIn(["L", 65, 14, False], log["passos"])
                    self.assertEqual(log["continue-pedra"], [[47, 16], True, []])
                    for tag in ("antes", "depois"):
                        self.assertEqual(log["continue-"+tag], [[65, 15], False, [[344, 10, 4, 68, 13]]])
