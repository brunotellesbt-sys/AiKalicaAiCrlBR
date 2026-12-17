"""As cinco margens do #234, o terminal e o Continue nas duas edições."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import struct
import sys
import unittest
from zipfile import ZipFile

from gen1_4_downloads import CURRENT, before_estuary

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-costa-234"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/costa-234"
sys.path.insert(0, str(ROOT / "Aqui/alerta-visual-234/ia1/v13"))
from triagem import inspect as survey, map_headers, pointer

M = run_path(str(PACK / "montar.py"))
ROWS = json.loads((PACK / "manifest.json").read_bytes())


def coast_source(ed):
    data = before_estuary(ROOT, ed)
    # O #254 exige x=4. Repor a base exata e testar x=5 na montagem atual.
    if CURRENT in ("mods/hoenn/gen1-4-estojo/manifest.json", "mods/hoenn/gen1-4-foz/manifest.json"):
        card = run_path(str(PACK.parent / "gen1-4-estojo/montar.py"))
        data = card["parent"](data, ed)
    if CURRENT in ("mods/hoenn/gen1-4-recuo/manifest.json", "mods/hoenn/gen1-4-estojo/manifest.json", "mods/hoenn/gen1-4-foz/manifest.json"):
        current = run_path(str(PACK.parent / "gen1-4-recuo/montar.py"))
        return current["parent"](data, ed)
    return data


def at(rom, n, x, y):
    w, h, grid = M["terrain"](rom, 37, n)
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError((n, x, y))
    return grid + 2 * (w * y + x)


def check(rom):
    for n, x, y, _, tile in M["edits"]():
        if struct.unpack_from("<H", rom, at(rom, n, x, y))[0] != tile:
            raise ValueError((n, x, y))
    for pos in M["deck_attributes"](rom):
        if struct.unpack_from("<I", rom, pos)[0] != 0x20000071:
            raise ValueError("camada do cais")
    table = M["extension"](rom)
    # A próxima camada reaproveita só o terminador. Os 98 registros
    # originais e a nova cauda inteira precisam continuar exatos.
    if ROOT / CURRENT != PACK / "manifest.json":
        later = run_path(str(PACK.parent / "gen1-4-fallarbor/montar.py"))
        table = table[:-2] + later["extension"]()
    if rom[M["APPEND"] : M["APPEND"] + len(table)] != table:
        raise ValueError("Continue")


class Coast234(unittest.TestCase):
    def test_build_and_migration(self):
        parent = json.loads((PACK.parent / "gen1-4-nicolas/manifest.json").read_bytes())
        for ed, row in ROWS.items():
            rom = coast_source(ed)
            check(rom)
            report = survey(rom)
            self.assertFalse(report["margens"] or report["saidas_nivel_zero"])
            self.assertEqual(row["parent_sha256"], parent[ed]["rom_sha256"])
            self.assertEqual(
                sha256((PACK / f"{ed}.bps").read_bytes()).hexdigest(), row["bps_sha256"]
            )
            table = M["extension"](rom)
            rows = list(struct.iter_unpack("<4BHH", table[:-2]))
            self.assertEqual(len(set(r[:4] for r in rows)), 98)
            self.assertEqual(
                Counter(r[:2] for r in rows),
                {
                    (37, 8): 17,
                    (37, 30): 17,
                    (37, 61): 12,
                    (37, 60): 12,
                    (76, 17): 7,
                    (90, 53): 5,
                    (37, 38): 14,
                    (91, 82): 1,
                    (37, 40): 13,
                },
            )
            self.assertIn((37, 38, 6, 13, 0x112B, 0x112A), rows)
            self.assertIn((37, 60, 26, 89, 0x112B, 0x112A), rows)
            self.assertIn((76, 17, 3, 36, 0x112B, 0x1131), rows)
            self.assertIn((91, 82, 7, 2, 0xF3F8, 0xF3F9), rows)
            self.assertIn((37, 40, 26, 57, 0x1283, 0x112B), rows)
            if ROOT / CURRENT != PACK / "manifest.json":
                continue
            self.assertEqual(
                report, json.loads((PROOF / f"inventario-{ed}.json").read_bytes())
            )
            before = bytearray(rom)
            for n, x, y, old, _ in M["edits"]():
                struct.pack_into("<H", before, at(rom, n, x, y), old)
            for pos in M["deck_attributes"](rom):
                struct.pack_into("<I", before, pos, 0x71)
            first = M["APPEND"]
            before[first : first + len(table)] = bytes(len(table))
            self.assertEqual(sha256(before).hexdigest(), row["parent_sha256"])
            self.assertEqual(M["install"](bytes(before), ed), rom)
            self.assertEqual(
                survey(before)["margens"],
                [
                    [37, 8, 22, 6, 6],
                    [37, 30, 19, 36, 39],
                    [37, 30, 19, 56, 59],
                    [37, 30, 19, 84, 88],
                    [37, 61, 66, 2, 4],
                ],
            )
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            for offset in [first + 2, M["CODE_END"] - 1, first - 1]:
                before[offset] ^= 1
                with self.assertRaisesRegex(ValueError, "Continue"):
                    M["attach"](before)
                before[offset] ^= 1

    def test_shared_bank_and_negative_controls(self):
        for ed in ROWS:
            rom = bytearray(coast_source(ed))
            # Os três atributos compartilhados só devem atingir o apoio da fachada.
            uses = []
            attributes = set(M["deck_attributes"](rom))
            for group, n, header in map_headers(rom):
                secondary = pointer(rom, pointer(rom, header) + 20)
                bank = pointer(rom, secondary + 16)
                tiles = {
                    640 + (pos - bank) // 4
                    for pos in attributes
                    if 0 <= pos - bank < 384 * 4
                }
                if not tiles:
                    continue
                w, h, o = M["terrain"](rom, group, n)
                for i, c in enumerate(struct.unpack_from(f"<{w * h}H", rom, o)):
                    if c & 1023 in tiles:
                        uses.append((group, n, i % w, i // w, c))
            self.assertEqual(
                uses,
                [
                    (37, 8, x, 15, 0xF3F8 if x == 4 else 0xF3FA if x == 11 else 0xF3F9)
                    for x in range(4, 12)
                ],
            )
            self.assertEqual(
                struct.unpack_from("<6H", rom, at(rom, 8, 17, 0)), (0x112B,) * 6
            )
            self.assertTrue(
                all(
                    t & 0x400 for t in struct.unpack_from("<6H", rom, at(rom, 8, 17, 1))
                )
            )
            for n, x, y, old, tile in M["edits"]():
                pos = at(rom, n, x, y)
                struct.pack_into("<H", rom, pos, old)
                with self.assertRaises(ValueError):
                    check(rom)
                struct.pack_into("<H", rom, pos, tile)
            for pos in [
                *(x + 3 for x in attributes),
                M["APPEND"],
                M["APPEND"] + len(M["extension"](rom)) - 1,
            ]:
                rom[pos] ^= 1
                with self.assertRaises(ValueError):
                    check(rom)
                rom[pos] ^= 1
            check(rom)

    def test_old_batteries_and_new_frames(self):
        with ZipFile(PROOF / "campo.zip") as archive:
            for ed, row in ROWS.items():
                for tag in (
                    "06",
                    "06-mar",
                    "07",
                    "08",
                    "09",
                    "leste",
                    "sul",
                    "telhado",
                    "37-38",
                    "37-40",
                    "91-82",
                    "90-53",
                    "76-17",
                    "37-60",
                ):
                    p = ed + "/"
                    report = json.loads(archive.read(p + tag + ".json"))
                    old, new = report["antes"], report["depois"]
                    self.assertEqual(old["rom"], row["parent_sha256"])
                    self.assertEqual(new["rom"], row["rom_sha256"])
                    self.assertEqual(new["save"], old["saves"][0]["save_sha256"])
                    self.assertEqual(len(old["janelas"][0]), len(new["janelas"][0]))
                    for a, b in zip(old["janelas"][0], new["janelas"][0]):
                        self.assertEqual(a[:2], b[:2])
                        self.assertNotEqual(a[2], b[2])
                    self.assertTrue(new["passos"])
                    self.assertGreaterEqual(len(new["saves"]), 2)
                    for run in (old, new):
                        for frame in run["imagens"]:
                            self.assertEqual(
                                sha256(archive.read(p + frame["arquivo"])).hexdigest(),
                                frame["sha256"],
                            )
                        for save in run["saves"]:
                            self.assertEqual(
                                sha256(archive.read(p + save["arquivo"])).hexdigest(),
                                save["save_sha256"],
                            )
