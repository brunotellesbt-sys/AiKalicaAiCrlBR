"""Preservar o desenho do cais e a abertura exclusiva do navio."""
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
                self.assertEqual(len(changes), 223)
                self.assertFalse(any(0x306 <= (a & 0x3ff) <= 0x31e for _, _, a, _ in changes))

                def at(x, y):
                    return tiles[w*y + x]

                self.assertEqual([at(71, y) for y in range(8)], [0x475]*7 + [0x47d])
                self.assertEqual([at(71, y) for y in range(8, 17)],
                                 [0x16eb] + [0x1643]*3 + [0x152b]*2 + [0x1643]*3)
                self.assertTrue(all(at(71, y) & 0x400 for y in range(20)))
                self.assertEqual([at(70, y) for y in (10, 14)], [0x1643]*2)
                self.assertTrue(all(at(x, 14) == 0x112b for x in range(66, 70)))
                self.assertTrue(all(at(x, y) == 0x152b for x in range(66, 71) for y in range(11, 14)))
                self.assertEqual(at(41, 17), 0x16ea)
                for x in range(42, 71):
                    self.assertEqual(at(x, 18 if 62 <= x <= 69 else 17), 0x1643)
                    self.assertEqual(at(x, 19), 0x152b)

                # Margem do porto, incluindo o recuo atrás do telhado.
                self.assertEqual([at(x, 3) for x in range(62, 66)],
                                 [0x1326, 0x131f, 0x131f, 0x1324])
                for y in (4, 5):
                    self.assertEqual([at(x, y) for x in range(62, 66)],
                                     [0x1320, 0x012b, 0x012b, 0x1321])
                self.assertEqual(at(61, 13), 0x727)
                self.assertEqual([at(x, 14) for x in range(41, 63)],
                                 [0x1325] + [0x131f]*20 + [0x1323])
                self.assertEqual([at(68, 7), at(68, 8), at(69, 8), at(70, 8)],
                                 [0x1324, 0x1322, 0x131f, 0x131f])

                # As outras cinco áreas do banco mantêm os gráficos e blocos em uso.
                bank = game.banks[516, 1][9:]
                expected = [bytearray(section) for section in old.resources[bank][:3]]
                actual = game.resources[bank]
                for data, new, first, count, size in zip(
                        expected, actual, (0x340, 0x2ea, 0x2ea), (7, 2, 2), (32, 16, 4)):
                    part = slice((first-512)*size, (first-512+count)*size)
                    self.assertFalse(any(data[part]))
                    self.assertTrue(any(new[part]))
                    data[part] = new[part]
                    self.assertEqual(data, new[:len(data)])
                    added = 0 if size == 32 else 9
                    self.assertEqual(len(new), len(data)+size*added)
                self.assertEqual(actual[3], old.resources[bank][3])

                # Todas as bordas têm os mesmos quatro quadrantes de água,
                # inclusive a mesma paleta. Os atributos vêm da peça original.
                primary = game.resources[game.banks[516, 0][9:]]
                sea = primary[1][16*0x12b:16*0x12b+8]
                for src, dst in build["SHORES"].items():
                    offset = dst - 512
                    self.assertEqual(actual[1][16*offset:16*offset+8], sea)
                    self.assertEqual(actual[2][4*offset:4*offset+4], primary[2][4*src:4*src+4])
                self.assertEqual(actual[2][-4:], primary[2][4*0xf7:4*0xf7+4])

                with ZipFile(PROOF / f"{edition}.zip") as z:
                    log = json.loads(z.read("campo.json"))
                    self.assertEqual(log["roms"], [sha256(b).hexdigest() for b in (base, rom)])
                    for area in ("norte", "rocha", "grama", "cerca"):
                        self.assertEqual(log["anterior-"+area], log["atual-"+area])
                    self.assertEqual(log["inicial-proa"][0], [71, 12])
                    self.assertEqual(log["proa"], [[70, 15], True, [[344, 10, 4, 68, 13]]])
                    self.assertEqual(log["continue-proa"], log["proa"])
                    for attempt in (["R", 70, 8, True], ["R", 69, 10, True],
                                    ["R", 69, 14, True], ["U", 70, 15, True],
                                    ["R", 70, 15, True], ["D", 41, 16, True]):
                        self.assertIn(attempt, log["passos"])
                    self.assertIn(["L", 65, 14, False], log["passos"])
                    self.assertEqual(log["continue-pedra"], [[47, 16], True, []])
                    for tag in ("antes", "depois"):
                        self.assertEqual(log["continue-"+tag], [[65, 15], False, [[344, 10, 4, 68, 13]]])
