"""A mata ao sul, a volta das rotas e a janela carregada antes do primeiro passo."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import struct
import unittest
from zipfile import ZipFile

from gen1_4_downloads import CURRENT

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-fallarbor"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/fallarbor-234"
ROWS = json.loads((PACK / "manifest.json").read_bytes())
M = run_path(str(PACK / "montar.py"))
EDITS = tuple(M["edits"]())
TABLE = M["extension"]()
# A camada de Cinnabar reaproveita o terminador após os 294 registros.
if CURRENT in ("mods/hoenn/gen1-4-recuo/manifest.json", "mods/hoenn/gen1-4-estojo/manifest.json",
               "mods/hoenn/gen1-4-foz/manifest.json"):
    NEXT = run_path(str(PACK.parent / "gen1-4-recuo/montar.py"))
    TABLE = TABLE[:-2] + NEXT["extension"]()


def address(rom, n, x, y):
    w, h, o = M["terrain"](rom, 0, n)
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError((n, x, y))
    return o + 2 * (w * y + x)


def validate(rom):
    if M["terrain"](rom, 0, 13) != (20, 28, M["GRID"]):
        raise ValueError("dimensões")
    for n, x, y, old, new in EDITS:
        if struct.unpack_from("<H", rom, address(rom, n, x, y))[0] != new:
            raise ValueError((n, x, y))
    first = M["APPEND"]
    if rom[first : first + len(TABLE)] != TABLE:
        raise ValueError("Continue")


class Fallarbor(unittest.TestCase):
    def test_build_pair(self):
        coast = json.loads(
            (PACK.parent / "gen1-4-costa-234/manifest.json").read_bytes()
        )
        self.assertEqual(Counter(c[0] for c in EDITS), {13: 119, 28: 10, 29: 49})
        self.assertEqual(len({c[:3] for c in EDITS}), 178)
        for ed, row in ROWS.items():
            self.assertEqual(row["parent_sha256"], coast[ed]["rom_sha256"])
            rom = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            validate(rom)
            if ROOT / CURRENT != PACK / "manifest.json":
                continue
            # A grade anterior continua na ROM. Reconstruir o #254 de entrada,
            # incluindo sua tabela inteira, e conferir o BPS nas duas direções.
            src = bytearray(rom)
            layout = M["pointer"](src, M["map_header"](src, 13))
            struct.pack_into("<I", src, layout + 4, 26)
            struct.pack_into("<I", src, layout + 12, 0x092DB218)
            for n, x, y, old, _ in EDITS:
                if n != 13:
                    struct.pack_into("<H", src, address(src, n, x, y), old)
            src[M["APPEND"] : M["END"]] = bytes(M["END"] - M["APPEND"])
            self.assertEqual(sha256(src).hexdigest(), row["parent_sha256"])
            self.assertEqual(M["install"](bytes(src), ed), rom)
            for pos in (
                M["APPEND"] - 3,
                M["GRID"],
                M["END"] - 1,
                address(src, 13, 2, 24),
            ):
                src[pos] ^= 1
                with self.assertRaises(ValueError):
                    M["attach"](src)
                src[pos] ^= 1

    def test_south_and_both_sides(self):
        new = {(n, x, y): tile for n, x, y, _, tile in EDITS}
        for n, x, y, a, b in EDITS:
            if a != 0x03FF and not a & 0x400:
                self.assertFalse(b & 0x400, (n, x, y))
            if not b & 0x400:
                self.assertNotIn(b & 1023, (0x206, 0x207))
        for x in range(20):
            self.assertIn(new[13, x, 25], (0x3279, 0x32A7))
            self.assertEqual(new[13, x, 26], 0x3606 + x % 2)
            self.assertEqual(new[13, x, 27], 0x0673 + x % 2)
        for y in range(18, 23):
            self.assertEqual([new[13, x, y] for x in (17, 18)], [0x32F0, 0x32F2])
        rows = list(struct.iter_unpack("<4BHH", M["extension"]()[:-2]))
        self.assertEqual(len(set(v[:4] for v in rows)), 294)
        self.assertEqual(Counter(v[1] for v in rows), {13: 178, 28: 29, 29: 87})
        self.assertIn((0, 13, 4, 33, 0x0620, 0x0622), rows)
        self.assertIn((0, 29, 47, 33, 0x03FF, 0x3606), rows)
        self.assertIn((0, 28, 4, 26, 0x3279, 0x32F0), rows)
        self.assertIn((0, 13, 27, 21, 0x3206, 0x3279), rows)

    def test_undo_each_cell(self):
        for ed in ROWS:
            rom = bytearray(
                (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            )
            for n, x, y, old, new in EDITS:
                pos = address(rom, n, x, y)
                struct.pack_into("<H", rom, pos, old)
                with self.assertRaises(ValueError):
                    validate(rom)
                struct.pack_into("<H", rom, pos, new)
            for offset in (0, 2, len(TABLE) - 1):
                rom[M["APPEND"] + offset] ^= 1
                with self.assertRaises(ValueError):
                    validate(rom)
                rom[M["APPEND"] + offset] ^= 1
            validate(rom)

    def test_field_and_continue(self):
        with ZipFile(PROOF / "campo.zip") as archive:
            for ed, row in ROWS.items():
                for tag in ("01", "02", "sul", "oeste", "leste", "rio"):
                    run = json.loads(archive.read(f"{ed}/{tag}.json"))
                    old, now = run["antes"], run["depois"]
                    self.assertEqual(old["rom"], row["parent_sha256"])
                    self.assertEqual(now["rom"], row["rom_sha256"])
                    self.assertEqual(now["save"], old["saves"][0]["save_sha256"])
                    self.assertEqual(now["janelas"][0], now["janelas"][-1])
                    self.assertTrue(now["janelas"][0])
                    self.assertEqual(len(old["janelas"][0]), len(now["janelas"][0]))
                    for a, b in zip(old["janelas"][0], now["janelas"][0]):
                        self.assertEqual(a[:2], b[:2])
                        self.assertNotEqual(a[2], b[2])
                    for batch in (old, now):
                        for items, key in (
                            ("saves", "save_sha256"),
                            ("imagens", "sha256"),
                        ):
                            for item in batch[items]:
                                data = archive.read(ed + "/" + item["arquivo"])
                                self.assertEqual(sha256(data).hexdigest(), item[key])
                    if tag == "01":
                        self.assertEqual(now["saves"][0]["grupo_numero"], [87, 3])
                    if tag in ("oeste", "leste"):
                        self.assertEqual(now["saves"][0]["grupo_numero"], [0, 13])
                        self.assertEqual(
                            now["saves"][-1]["grupo_numero"],
                            [0, 29 if tag == "oeste" else 28],
                        )
                    if tag == "02":
                        self.assertEqual(
                            {p[3][0] for p in now["passos"] if p[3][1] == 25},
                            set(range(20)),
                        )
