"""Checar a grade, as bordas de câmera e a travessia de controle em Dewford."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into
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
                                 {505: 88, 1214: 31, 1514: 12})
                for key, rows in changes.items():
                    lid = game.lids[key]
                    layout = game.layouts[lid]
                    width = int.from_bytes(base[layout:layout + 4], "little")
                    for x, y, old, new in rows:
                        pos = pointer(base, layout + 12) + 2 * (width * y + x)
                        self.assertEqual(int.from_bytes(base[pos:pos + 2], "little"), old)
                        self.assertEqual(old >> 10, new >> 10)
                        self.assertEqual(behavior(game, lid, old & 1023),
                                         behavior(game, lid, new & 1023))
                        pack_into("<H", expected, pos, new)

                for site, old, new in build["CALLS"]:
                    self.assertEqual(base[site:site + 4], build["common"]["call"](old, site))
                    expected[site:site + 4] = build["common"]["call"](new, site)
                start, end = build["START"], build["END"]
                self.assertEqual(base[start:end], bytes(end - start))
                self.assertIn(build["table"](game), rom[start:end])
                expected[start:end] = rom[start:end]
                self.assertEqual(sha256(expected).digest(), sha256(rom).digest())

                with ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                    log = json.loads(z.read("teste.json"))
                    self.assertEqual(log["antes"]["sha256"], sha256(base).hexdigest())
                    self.assertEqual(log["depois"]["sha256"], sha256(rom).hexdigest())
                    fields = log["depois"]["campo"]
                    self.assertEqual(fields["save-anterior"], [0, 11, 4, 0, False])
                    self.assertEqual(fields["volta"], [0, 21, 64, 19, False])
                    self.assertTrue(fields["chegada104"][4])
                    self.assertEqual(fields, {**log["antes"]["campo"], "save-anterior": fields["cidade"]})
                    self.assertLessEqual(set(build["BANDS"]) | set(changes),
                                         {tuple(pos[:2]) for pos in fields.values()})
