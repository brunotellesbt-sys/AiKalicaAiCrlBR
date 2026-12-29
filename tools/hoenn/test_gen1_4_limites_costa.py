"""Checar a grade, as bordas de câmera e a travessia de controle em Dewford."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-limites-costa"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer


def behavior(game, lid, tile):
    cut = game.limits[lid][0]
    bank = pointer(game.data, game.layouts[lid] + (16 if tile < cut else 20))
    attrs = pointer(game.data, bank + 16)
    stride = 4 if cut == 640 else 2
    pos = attrs + stride * (tile % cut)
    return int.from_bytes(game.data[pos:pos + stride], "little") & (511 if stride == 4 else 255)


class CoastalEdges(TestCase):
    def test_shared_corners(self):
        game = Campaign(rom_at_layer(ROOT, "Normal", MOD.name))

        def tile(key, x, y):
            for x1, x2, y1, y2, art in build["BANDS"][key]:
                if x1 <= x <= x2 and y1 <= y <= y2:
                    if isinstance(art, int):
                        return art
                    return art[((x - x1) % 2 + 2 * ((y - y1) % 2)) % len(art)]
            # Alguns trechos usam o próprio padrão 2×2 da borda do mapa.
            layout = game.layouts[game.lids[key]]
            border = pointer(game.data, layout + 8)
            index = (x % 2) + 2 * (y % 2)
            return unpack_from("<H", game.data, border + 2 * index)[0] & 0x3FF

        for x in range(14, 40, 2):
            self.assertEqual([tile((0, 35), x + col, y)
                              for y in (101, 102, 103) for col in (0, 1)],
                             [0x1CE, 0x1CF, 0x1D6, 0x1D7, 0x1E6, 0x1E7])
        self.assertEqual(tile((0, 35), 39, 100), 0x01)
        for a, b, dx, dy, x0, y0, w, h in (
            ((0, 36), (0, 35), 40, 80, -7, 20, 14, 5),
            ((0, 36), (0, 5), -80, 10, 73, 20, 7, 1),
            ((0, 36), (0, 37), -20, -20, 60, 20, 7, 1),
            ((0, 37), (0, 38), 100, -40, -7, 33, 3, 7),
            ((0, 5), (0, 39), -80, 10, 73, -5, 7, 5),
            ((37, 60), (37, 61), 48, -80, -7, 73, 7, 7),
            ((37, 60), (37, 61), 48, -80, 24, 73, 7, 7),
            ((37, 24), (37, 5), 12, -40, -7, 35, 7, 5),
            ((37, 32), (37, 33), 72, -40, 0, 60, 7, 5),
            ((37, 12), (37, 45), -24, 120, 17, -5, 7, 5),
            ((37, 58), (37, 17), -48, -40, 41, 40, 7, 5),
        ):
            with self.subTest(origin=a, neighbor=b):
                for x in range(x0, x0 + w):
                    for y in range(y0, y0 + h):
                        self.assertEqual(tile(a, x, y), tile(b, x + dx, y + dy), (x, y))

    def test_pair(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                game = Campaign(base)
                expected = bytearray(base)
                changes = build["edits"]()
                self.assertEqual({game.lids[k]: len(rows) for k, rows in changes.items()},
                                 {6: 2, 37: 47, 505: 88, 1214: 80, 1514: 12})
                corner = list(build["corner"](game, (0, 36)))
                self.assertIn((80, 80, 20, 20, 0x1F9), corner)
                self.assertIn((81, 81, 20, 20, 0x192), corner)
                self.assertEqual(changes[0, 5], [(0, 30, 0x1170, 0x15F9), (1, 30, 0x1192, 0x1592)])
                self.assertEqual({(x, y) for x, y, _, new in changes[90, 98] if new == 0x1643},
                                 {(x, 9) for x in range(33, 63)})
                for key, rows in changes.items():
                    lid = game.lids[key]
                    layout = game.layouts[lid]
                    width = int.from_bytes(base[layout:layout + 4], "little")
                    for x, y, old, new in rows:
                        pos = pointer(base, layout + 12) + 2 * (width * y + x)
                        self.assertEqual(int.from_bytes(base[pos:pos + 2], "little"), old)
                        if key == (90, 98):
                            self.assertEqual(new, 0x1643 if y == 9 and x >= 33 else 0x112B)
                            self.assertEqual(behavior(game, lid, new & 1023), 21)
                            self.assertEqual(old & 0xC00, new & 0xC00)
                        elif key == (0, 36):
                            self.assertEqual((old, new), (0x3170, 0x1170))
                        elif key != (0, 5):
                            self.assertEqual(old >> 10, new >> 10)
                            self.assertEqual(behavior(game, lid, old & 1023),
                                             behavior(game, lid, new & 1023))
                        pack_into("<H", expected, pos, new)

                for site, old, new in build["CALLS"]:
                    self.assertEqual(base[site:site + 4], build["common"]["call"](old, site))
                    expected[site:site + 4] = build["common"]["call"](new, site)
                start, end = build["START"], build["END"]
                self.assertEqual(base[start:end], bytes(end - start))
                first, extra = build["table"](game)
                directory = build["DIRECTORY"]
                self.assertEqual(rom[directory:directory + len(first)], first)
                addr, limit = build["EXTRA"], build["LIMIT"]
                self.assertEqual(base[addr:limit], bytes(limit - addr))
                expected[addr:addr + len(extra)] = extra
                expected[start:end] = rom[start:end]
                self.assertEqual(sha256(expected).digest(), sha256(rom).digest())

                with ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                    log = json.loads(z.read("teste.json"))
                    self.assertEqual(log["antes"]["sha256"], sha256(base).hexdigest())
                    self.assertEqual(log["depois"]["sha256"], sha256(rom).hexdigest())
                    surf = log["depois"]["surf"]
                    self.assertEqual(len(surf), 37)
                    self.assertEqual(surf[13:15], [["R", 0, 5, 0, 29], ["D", 0, 5, 0, 29]])
                    self.assertEqual(surf[31], ["L", 0, 36, 66, 19])
                    self.assertEqual(surf[-3:], [["U", 90, 98, 36, 10], ["D", 90, 98, 36, 8],
                                                ["U", 90, 98, 29, 9]])
                    fields = log["depois"]["campo"]
                    for slug in ("lago", "canal", "canal-oeste", "sul122", "enseada124",
                                 "tanoby", "tanoby-leste", "ilha1", "mata14", "ilha7",
                                 "rota6-sul", "mar14", "ilha3"):
                        self.assertNotEqual(fields[slug + "-ida"][:2], fields[slug + "-chegada"][:2])
                        self.assertEqual(fields[slug + "-ida"], fields[slug + "-volta"])
                    self.assertEqual(fields["save-anterior"], [0, 11, 4, 0, False])
                    self.assertEqual(fields["volta"], [0, 21, 64, 19, False])
                    self.assertTrue(fields["chegada104"][4])
                    self.assertEqual(fields, {**log["antes"]["campo"], "save-anterior": fields["cidade"]})
                    self.assertLessEqual(set(build["BANDS"]) | set(changes),
                                         {tuple(pos[:2]) for pos in fields.values()})
