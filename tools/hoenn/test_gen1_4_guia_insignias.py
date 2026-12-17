"""Guia das 24 insígnias. Testa a saída das duas ROMs e a prova no mGBA."""

import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import unittest

from PIL import Image
from gen1_4_downloads import rom_at_layer
from test_gen1_4_estojo import digest
from test_lavender_save_migration import latest_save_block

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-guia-insignias"
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/guia-insignias"
M = run_path(str(PACK / "montar.py"))
PRIOR = "gen1-4-paginas-estojo"
EDITIONS = ("Normal", "Hard")
OK, MISSING = "d4e21da003c2ad86", "812a63a96b76813b"


def crop(frame, box):
    return digest(frame.crop(box).tobytes())[:16]


class BadgeGuide(unittest.TestCase):
    def test_only_card_and_exact_reversal(self):
        for ed in EDITIONS:
            data = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](data, ed)
            self.assertEqual(base, rom_at_layer(ROOT, ed, PRIOR))
            self.assertEqual(M["install"](base, ed), data)
            with self.assertRaises(ValueError):
                M["install"](data, ed)
            with self.assertRaises(ValueError):
                M["parent"](base, ed)
            cursor = 0
            for at, end, target in [
                (0x22E8DC, 0x22E8E0, 0x4F3BDA),
                (0x22E960, 0x22E964, 0x4F3BE4),
                (0x22FF8E, 0x22FF98, 0x4F3B90),
            ]:
                self.assertEqual(data[cursor:at], base[cursor:at])
                hi, lo = unpack_from("<HH", data, at)
                self.assertEqual((hi >> 11, lo >> 11), (30, 31))
                self.assertEqual(at + 4 + ((hi & 2047) << 12) + 2 * (lo & 2047), target)
                cursor = end
            self.assertEqual(data[cursor:0x4F3B90], base[cursor:0x4F3B90])
            self.assertEqual(base[0x4F3B90:0x4F3F03], bytes(883))
            self.assertEqual(data[0x4F3F03:], base[0x4F3F03:])
            self.assertEqual(data[0x4F3C70:0x4F3F03], M["table"]())

    def test_badge_labels_and_status(self):
        old = run_path(str(PACK.parent / PRIOR / "montar.py"))
        encode = old["encode"]
        table = M["table"]()
        self.assertEqual(table[650:], encode("FALTA") + encode("OK"))
        for i, (leader, city) in enumerate(M["BADGES"]):
            start = 26 * (i + 1)
            self.assertEqual(
                table[start : start + 26],
                encode(f"<{i % 8 + 1}> {leader}  {city}").ljust(26, bytes(1)),
            )
        self.assertEqual(M["BADGES"][15], ("BLUE", "VIRIDIAN"))
        self.assertEqual(
            [name for name, _ in M["BADGES"][16:]],
            "MORTY WHITNEY STEVEN BUGSY CANDICE CLAIR KAREN OAK".split(),
        )

    def test_native_controls_and_save(self):
        for ed in EDITIONS:
            folder = PROOF / ed
            report = json.loads((folder / "registro.json").read_bytes())
            self.assertEqual(report["rom"], M["metadata"](ed)["rom_sha256"])
            self.assertEqual(report["continue"], report["completo"])
            labels = [name for name, _ in report["completo"]]
            self.assertEqual(len(set(labels)), 24)
            for case, banks in (
                ("completo", (255,) * 3),
                ("parcial", (129, 72, 2)),
                ("vazio", (0,) * 3),
            ):
                expected = [
                    [label, OK if banks[i // 8] & (1 << (i % 8)) else MISSING]
                    for i, label in enumerate(labels)
                ]
                self.assertEqual(report[case], expected)
            for page, index in enumerate((3, 15, 17), 1):
                for case in ("parcial", "continue"):
                    with Image.open(folder / f"{case}-{page}.png") as frame:
                        self.assertEqual(frame.size, (240, 160))
                        self.assertEqual(
                            report[case][index],
                            [
                                crop(frame, (24, 136, 174, 144)),
                                crop(frame, (174, 136, 216, 144)),
                            ],
                        )
            seed = (
                PROOF.parent / "paginas-estojo/canal" / ed / "canal.sav"
            ).read_bytes()
            saved = (folder / "retorno.sav").read_bytes()
            self.assertEqual(
                (digest(seed), digest(saved)), (report["origem"], report["save"])
            )
            self.assertNotEqual(seed, saved)
            a, b = map(latest_save_block, (seed, saved))
            for buf in (a, b):
                self.assertEqual(unpack_from("<hhBB", buf), (2, 30, 96, 8))
            self.assertEqual(a[0x1E30:0x2198], b[0x1E30:0x2198])
