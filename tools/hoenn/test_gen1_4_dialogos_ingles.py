"""English text, line limits and unchanged scripts for both Gen 1–4 builds."""

from pathlib import Path
from runpy import run_path
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-dialogos-ingles"
BUILD = run_path(str(MOD / "montar.py"))


class EnglishDialogue(TestCase):
    def test_catalog(self):
        strings = {offset: text for offset, _, text in BUILD["catalog"]()}
        self.assertEqual(len(strings), 63)
        self.assertIn("four times", strings[0x3EED1E])
        self.assertIn("6 BADGES", strings[0x5199A4])
        self.assertIn("5 STAR PIECES", strings[0x5199CE])
        self.assertIn("5 STAR PIECES", strings[0x519B3A])
        self.assertIn("ROUTE 26", strings[0x4E67A8])
        locations = [s for pos, s in strings.items() if 0x411835 <= pos <= 0x4118BC]
        self.assertEqual(len(locations), 8)
        for offset, text in strings.items():
            with self.subTest(offset=hex(offset)):
                expanded = text.replace("{STR_VAR_1}", "LUFFY").replace(
                    "{STR_VAR_2}", max(locations, key=len)
                )
                self.assertNotRegex(
                    expanded,
                    r"[{}]|(?i:\b(você|volte|rota|ilha|porto|vença|para|seu|praia|vendedor|ciclistas)\b)",
                )
                # Four Pokédex captions use the small font on a single line.
                limit = 36 if 0x411E0B <= offset <= 0x411E7B else 32
                for page in expanded.split("¶"):
                    self.assertLessEqual(page.count("|"), 1)
                    for line in page.split("|"):
                        self.assertTrue(0 < len(line) <= limit, line)

    def test_roms(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                base = BUILD["parent"](rom, edition)
                self.assertEqual(BUILD["install"](base, edition), rom)
                self.assertEqual(BUILD["translate"](base, edition), rom)
                cursor = 0
                for offset, size, text in BUILD["catalog"]():
                    # Everything between strings, including script pointers, must match.
                    self.assertEqual(rom[cursor:offset], base[cursor:offset])
                    cursor = offset + size + 1
                    expected = BUILD["encode"](text).ljust(size + 1, b"\xff")
                    self.assertEqual(rom[offset:cursor], expected, hex(offset))
                    self.assertFalse(base[offset:cursor] in rom, hex(offset))
                self.assertEqual(rom[cursor:], base[cursor:])
