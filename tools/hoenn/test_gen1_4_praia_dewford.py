"""Verificar a curva junto à banca e a volta a pé em Cinnabar."""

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
MOD = ROOT / "mods/hoenn/gen1-4-praia-dewford"
PROOF = ROOT / "Aqui/l2-praia"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

build = run_path(str(MOD / "montar.py"))
tables = run_path(str(MOD.parent / "gen1-4-mar-aberto/montar.py"))["tables"]


def block(game, lid, x, y):
    data = game.data
    layout = game.layouts[lid]
    w = unpack_from("<I", data, layout)[0]
    cell = unpack_from("<H", data, pointer(data, layout + 12) + 2 * (w * y + x))[0]
    cut = game.limits[lid][0]
    t = cell & 1023
    bank = pointer(data, layout + (20 if t >= cut else 16))
    idx = t - cut if t >= cut else t
    art = unpack_from("<8H", data, pointer(data, bank + 12) + 16 * idx)
    return cell, art


def verify(game):
    for y, cell in enumerate((0x3287, 0x36E2, 0x36E4), 13):
        v, b = block(game, 23, 3, y)
        wave = (0x9FFE, 0x9219) if y < 15 else (0x9A05, 0x9A01)
        if v != cell or b[5::2] != wave or b[1:4:2] != (0x41C7, 0x41C6):
            raise ValueError("Praia interrompida na banca")
    cell, curve = block(game, 23, 3, 12)
    if cell != 0x32E7 or curve[4:] != (0x9219, 0x920B, 0x9201, 0x9218):
        raise ValueError("Curva acima da banca")
    border = pointer(game.data, game.layouts[489] + 8)
    if unpack_from("<4H", game.data, border) != (0x1643,) * 4:
        raise ValueError("Pedras projetadas além do contorno")
    for x, y in (
        [(x, 0) for x in range(12, 24)]
        + [(x, 1) for x in range(12, 24)]
        + [(23, y) for y in range(2, 7)]
        + [(22, 6)]
    ):
        if block(game, 489, x, y)[0] >> 10 != 12:
            raise ValueError("Passagem de Cinnabar interrompida")
    if block(game, 489, 23, 7)[0] != 0x1120:
        raise ValueError("Margem sobre o nadador")
    for y in range(8):
        v, b = block(game, 511, 0, y)
        if y < 2:
            if v != 0x16E6 or b != (
                0x10AC,
                0x41C7,
                0x109C,
                0x41C6,
                0x41E2,
                0x41E3,
                0x41E4,
                0x41E5,
            ):
                raise ValueError("Recife invisível ou transponível")
        elif v != (0x1131 if y == 7 else 0x112A):
            raise ValueError("Contorno ou canal da Rota 20 interrompido")


class CoastTests(TestCase):
    def test_layer(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                old, new = Campaign(base), Campaign(rom)
                with self.assertRaisesRegex(ValueError, "banca"):
                    verify(old)
                verify(new)
                for k in (build["CINNABAR"], build["ROTA20"], build["DEWFORD"]):
                    self.assertEqual(old.map(k), new.map(k))
                for y in range(13, 16):
                    self.assertEqual(
                        block(old, 23, 3, y)[1][4::2], block(new, 23, 3, y)[1][4::2]
                    )
                for x in range(17, 23):
                    self.assertEqual(
                        block(old, 489, x, 1)[1][4:], block(new, 489, x, 1)[1][4:]
                    )
                prepared, entries = build["prepare"](old)
                self.assertEqual(
                    {k: len(v) for k, v in entries.items()},
                    {(0, 22): 1, (37, 8): 17, (37, 38): 8},
                )
                expected = bytearray(prepared)
                pack_into(
                    "<4H",
                    expected,
                    pointer(base, old.layouts[489] + 8),
                    *([0x1643] * 4),
                )
                for k, changes in entries.items():
                    layout = old.layouts[old.lids[k]]
                    w = unpack_from("<I", base, layout)[0]
                    for x, y, a, b in changes:
                        pos = pointer(base, layout + 12) + 2 * (w * y + x)
                        self.assertEqual(unpack_from("<H", base, pos)[0], a)
                        pack_into("<H", expected, pos, b)
                code = rom[build["CODE"] : build["TABLE"]]
                self.assertEqual(
                    sha256(code).hexdigest(),
                    "3e2f6db767b5ead5d35bf60d1509b40fcee689d157b396bd12fe97fd47be7623",
                )
                build["hook"](expected, tables(entries, old), code)
                self.assertEqual(sha256(rom).digest(), sha256(expected).digest())
                for lid, x, y, broken in [
                    (23, 3, 12, 0x3241),
                    (489, 23, 4, 0x112A),
                    (511, 0, 1, 0x152A),
                    (511, 0, 4, 0x152A),
                ]:
                    layout = new.layouts[lid]
                    w = unpack_from("<I", rom, layout)[0]
                    pos = pointer(rom, layout + 12) + 2 * (w * y + x)
                    faulty = bytearray(rom)
                    pack_into("<H", faulty, pos, broken)
                    with self.assertRaises(ValueError):
                        verify(Campaign(bytes(faulty)))

    def test_native_proofs(self):
        manifest = json.loads((MOD / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / (ed + ".zip")) as z:
                report = json.loads(z.read("teste.json"))
                self.assertEqual(report["antes"], manifest[ed]["parent_sha256"])
                self.assertEqual(report["depois"], manifest[ed]["rom_sha256"])
                paths = report["percursos"]
                self.assertEqual(
                    sum(len(p) for _, p, _, wall in paths if not wall), 162
                )
                self.assertEqual(sum(wall for _, _, _, wall in paths), 5)
                self.assertIn(
                    [[37, 8, 12, 1], "U" + "R" * 11 + "D" * 6 + "L", False, False],
                    paths,
                )
                self.assertIn([[37, 8, 23, 8], "RUUUUUU", True, False], paths)
                saves = [p for p in z.namelist() if p.endswith(".sav")]
                self.assertEqual(len(saves), 18)
                for name in saves:
                    self.assertEqual(len(z.read(name)), 131072)
                    self.assertEqual(sha256(z.read(name)).hexdigest(), report[name])
                for tag in (
                    "banca",
                    "ponte",
                    "casa",
                    "norte",
                    "leste",
                    "placa",
                    "mar",
                    "quina",
                ):
                    self.assertNotEqual(
                        z.read(tag + "-antes.png"), z.read(tag + "-depois.png")
                    )
