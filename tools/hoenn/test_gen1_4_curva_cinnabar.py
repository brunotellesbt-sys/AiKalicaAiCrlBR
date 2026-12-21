"""Somente duas pedras e a atualização de Continue no canto de Cinnabar."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import sys
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-curva-cinnabar"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

build = run_path(str(MOD / "montar.py"))
tables = run_path(str(MOD.parent / "gen1-4-mar-aberto/montar.py"))["tables"]


class Curve(TestCase):
    def test_two_rocks_and_saved_view(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                game = Campaign(base)
                expected = bytearray(base)
                for lid, x, y, old, new in (
                    (621, 22, 49, 0x1643, 0x112B),
                    (511, 0, 1, 0x16E6, 0x112A),
                    (621, 22, 48, 0x1643, 0x1643),
                    (621, 23, 49, 0x1643, 0x1643),
                    (511, 0, 0, 0x16E6, 0x16E6),
                    (511, 1, 1, 0x1643, 0x1643),
                ):
                    layout = game.layouts[lid]
                    width = unpack_from("<I", base, layout)[0]
                    pos = pointer(base, layout + 12) + 2 * (x + y * width)
                    self.assertEqual(unpack_from("<H", base, pos)[0], old)
                    self.assertEqual(unpack_from("<H", rom, pos)[0], new)
                    pack_into("<H", expected, pos, new)
                code = rom[build["CODE"] : build["TABLE"]]
                build["hook"](expected, tables(build["EDITS"], game), code)
                self.assertEqual(sha256(expected).digest(), sha256(rom).digest())
                with ZipFile(ROOT / "Aqui/l2-curva" / (ed + ".zip")) as z:
                    report = json.loads(z.read("teste.json"))
                    self.assertEqual(report["antes"], sha256(base).hexdigest())
                    self.assertEqual(report["depois"], sha256(rom).hexdigest())
                    for tag in ("norte", "leste"):
                        for suffix in ("antes", "depois"):
                            name = f"{tag}-{suffix}.sav"
                            self.assertEqual(
                                sha256(z.read(name)).hexdigest(), report[name]
                            )
                    self.assertNotEqual(
                        z.read("curva-antes.png"), z.read("curva-depois.png")
                    )
