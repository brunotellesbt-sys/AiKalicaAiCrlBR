"""Conferir a orla da Ilha 5 e os prolongamentos fora da grade."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-divisas-mar"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer


class DivisasMar(TestCase):
    def test_bordas(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                game = Campaign(rom)
                points = build["bands"](game)
                self.assertEqual(
                    (len(points), len({k for k, x, y in points})), (422, 50)
                )
                expected = bytearray(base)
                for lid in (650, 651):
                    start = pointer(rom, game.layouts[lid] + 8)
                    self.assertEqual(base[start : start + 8], pack("<H", 0x1D9) * 4)
                    expected[start : start + 8] = pack("<H", 0x1643) * 4
                for key, x, y in points:
                    w, h = unpack_from("<II", rom, game.layouts[game.lids[key]])
                    self.assertFalse(0 <= x < w and 0 <= y < h)
                for k in [(91, 99), (92, 91), (95, 94)]:
                    self.assertEqual(
                        [x for x in range(-4, 12) if (k, x, 0) in points],
                        [-4, -3, -2, -1, 8, 9, 10, 11],
                    )
                site, code, table = (build[n] for n in ("SITE", "CODE", "TABLE"))
                expected[site : site + 4] = build["common"]["call"](code, site)
                expected[code:table] = rom[code:table]
                data = pack("<I", len(points)) + b"".join(
                    pack("<4B", y + 7, x + 7, n, g) for (g, n), x, y in sorted(points)
                )
                expected[table : table + len(data)] = data
                self.assertEqual(sha256(rom).digest(), sha256(expected).digest())
                with ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                    proof = json.loads(z.read("campo.json"))
                    for key, data in (("antes", base), ("depois", rom)):
                        self.assertEqual(proof[key], sha256(data).hexdigest())
                        self.assertEqual(
                            proof["save-" + key],
                            sha256(z.read(key + ".sav")).hexdigest(),
                        )
                    self.assertEqual(proof["canal-antes"], "....#......#...")
                    for key in ("canal", "norte", "volta"):
                        self.assertEqual(proof[key], "#####......####")
                    self.assertEqual(proof["ilha-antes"][6], ".")
                    self.assertEqual(proof["ilha"][6], proof["retomada"][6])
                    self.assertEqual(proof["ilha"][6], "#")
