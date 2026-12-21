"""A passagem usa o piso local, preserva a arte e não atravessa a base."""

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
MOD = ROOT / "mods/hoenn/gen1-4-telhados"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/telhados"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

build = run_path(str(MOD / "montar.py"))
tables = run_path(str(MOD.parent / "gen1-4-mar-aberto/montar.py"))["tables"]


class PassageTests(TestCase):
    def test_passages_preserve_structures(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                before = Campaign(base)
                prepared, entries = build["prepare"](before)
                self.assertEqual(
                    (len(entries), sum(map(len, entries.values()))), (26, 258)
                )
                expected = bytearray(prepared)
                wet = 0
                for key, rows in entries.items():
                    lid = before.lids[key]
                    layout = before.layouts[lid]
                    width, height = unpack_from("<II", base, layout)
                    start = pointer(base, layout + 12)
                    cut = before.limits[lid][0]
                    for x, y, a, b in rows:
                        self.assertTrue(0 <= x < width and 0 <= y < height)
                        pos = start + 2 * (y * width + x)
                        self.assertEqual(unpack_from("<H", base, pos)[0], a)
                        self.assertEqual(a & 1023, b & 1023)
                        self.assertEqual(a & 0xC00, 0x400)
                        self.assertIn(b >> 10, (4, 12, 20))
                        pack_into("<H", expected, pos, b)
                        if y + 1 < height:
                            self.assertTrue(
                                unpack_from("<H", rom, pos + width * 2)[0] & 0xC00
                            )
                        t = b & 1023
                        bank = pointer(rom, layout + (16 if t < cut else 20))
                        idx = t if t < cut else t - cut
                        stride = 4 if cut == 640 else 2
                        attrs = pointer(rom, bank + 16) + idx * stride
                        attr = int.from_bytes(rom[attrs : attrs + stride], "little")
                        if b >> 12 == 1:
                            wet += 1
                            self.assertEqual(
                                attr,
                                0x2000415
                                if stride == 4
                                else (0x15 if key == (0, 29) else 0x10),
                            )
                        else:
                            self.assertEqual(attr, 0)
                        art = pointer(rom, bank + 12) + 16 * idx
                        self.assertTrue(any(rom[art + 8 : art + 16]))
                        self.assertEqual(
                            rom[art + 8 : art + 16], base[art + 8 : art + 16]
                        )
                        if key == (37, 8) and y == 1:
                            primary = pointer(rom, layout + 16)
                            ground = pointer(rom, primary + 12) + 16 * (
                                0x134 if x == 22 else 0x133
                            )
                            self.assertEqual(
                                rom[art : art + 8], base[ground : ground + 8]
                            )
                        else:
                            self.assertEqual(rom[art : art + 8], base[art : art + 8])
                self.assertEqual(wet, 53)
                # Reconstituir o restante sem exigir binutils ARM no executor dos testes.
                code = rom[build["CODE"] : build["TABLE"]]
                self.assertEqual(
                    sha256(code).hexdigest(),
                    "b42432bf0561271f0994d0a62fbbf8cff6fbaf756de4f4daeb2f03b62f1cafe4",
                )
                build["hook"](expected, tables(entries, before), code)
                self.assertEqual(sha256(rom).digest(), sha256(expected).digest())

    def test_round_trips_and_continue(self):
        manifest = json.loads((MOD / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / (ed + ".zip")) as z:
                report = json.loads(z.read("teste.json"))
                self.assertEqual(report["antes"], manifest[ed]["parent_sha256"])
                self.assertEqual(report["depois"], manifest[ed]["rom_sha256"])
                self.assertEqual(len(report["casos"]), 48)
                for i, (row, case) in enumerate(
                    zip(build["ROWS"], report["casos"], strict=True)
                ):
                    k, x, y, w, level = row
                    self.assertEqual(case[:6], [*k, x, y, w, level])
                    self.assertEqual(len(case[-1]), 2 * w)
                    for suffix in ["base", "meio"]:
                        save = f"{i:02d}-{suffix}.sav"
                        self.assertEqual(sha256(z.read(save)).hexdigest(), report[save])
                    for tag in ["base", "antes", "meio", "retomada", x, x + w - 1]:
                        self.assertTrue(
                            z.read(f"{i:02d}-{tag}.png").startswith(b"\x89PNG")
                        )
                for tag in ("ginasio", "copa", "porto"):
                    for time in ("antes", "depois"):
                        name = f"{tag}-{time}.sav"
                        self.assertEqual(len(z.read(name)), 131072)
                        self.assertEqual(sha256(z.read(name)).hexdigest(), report[name])
                    self.assertNotEqual(
                        z.read(tag + "-antes.png"), z.read(tag + "-retomada.png")
                    )
