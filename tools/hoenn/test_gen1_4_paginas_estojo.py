"""Páginas do cartão local nas edições Gen 1–4 Normal e Hard."""

import json
from pathlib import Path
from runpy import run_path
import struct
import unittest
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_estojo import PAGES, STRIP, capture, digest, occupancy
from test_lavender_save_migration import latest_save_block


ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-paginas-estojo"
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/paginas-estojo"
M = run_path(str(PACK / "montar.py"))
BAND = (70, 111, 220, 120)
# Recortes conferidos no mGBA, na ordem Hoenn, Kanto e Extras.
REFERENCES = {
    "completo": ("c36f098df77c8ce5", "9cd65a9a6ac87c60", "c392ddc2ca3c3864"),
    "parcial": ("114a3e312d9bce15", "802c68b5111fead8", "eaa6cc7ea3de5402"),
    "vazio": ("e691f1730584a310", "0db1c282d85f9670", "20c03bf5deec6514"),
    "nove": ("38ee1a1b807ab3e7", "fcba588e2fd7b076", "79a0a9923408681c"),
    "dez": ("958cda55b869b7f2", "4768efeeff79ddbb", "0b9b2769bff74c32"),
}


class BadgePages(unittest.TestCase):
    def test_card_only_and_exact_reversal(self):
        prior = json.loads((PACK.parent / "gen1-4-foz/manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            self.assertEqual(digest(base), prior[ed]["rom_sha256"])
            self.assertEqual(M["install"](base, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            # Todo o restante, inclusive as rotinas de Continue, permanece igual.
            cursor = 0
            for a, b in [
                (0x22E938, 0x22E939),
                (0x22E93A, 0x22E93B),
                (0x22E942, 0x22E943),
                (0x22E94E, 0x22E94F),
                (0x22EA3A, 0x22EA5C),
                (0x22EAC0, 0x22EAC4),
                (0x22EAC8, 0x22EACC),
                (0x452352, 0x452392),
            ]:
                self.assertEqual(rom[cursor:a], base[cursor:a])
                cursor = b
            self.assertEqual(rom[cursor:], base[cursor:])
            # B Thumb com deslocamento negativo para o desenho compartilhado.
            branch = struct.unpack_from("<H", rom, 0x22EA3A)[0]
            self.assertEqual(branch >> 10, 0b111001)
            self.assertEqual(0x22EA3E + 2 * ((branch & 0x7FF) - 2048), 0x22E934)
            for i, slot in enumerate((0x22EAC0, 0x22EAC8, 0x22EACC)):
                self.assertEqual(base.count(base[slot : slot + 4]), 1)
                text = struct.unpack_from("<I", rom, slot)[0] - 0x08000000
                self.assertEqual(text, (0x22EA3C, 0x452372, 0x452352)[i])
                self.assertEqual(
                    rom[text : text + 6],
                    bytes([0xC6, 0x7B, 0xA2 + i, 0xBA, 0xA4, 0x7C]),
                )
                self.assertEqual(rom[text + 6], 0xCC)
                self.assertEqual(rom[text + 31], 0xFF)

    def test_all_nine_transitions_and_captions(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            info = json.loads((folder / "resultado.json").read_bytes())
            self.assertEqual(info["rom"], M["metadata"](ed)["rom_sha256"])
            self.assertEqual(info["antes"], M["metadata"](ed)["parent_sha256"])
            self.assertEqual(
                set(info["entradas"]), set(REFERENCES) | {"antes", "continue"}
            )
            for i, page in enumerate(PAGES):
                before = capture(folder, "antes", page)
                full = capture(folder, "completo", page)
                empty = capture(folder, "vazio", page)
                self.assertNotEqual(
                    before.crop(BAND).tobytes(), full.crop(BAND).tobytes()
                )
                for rect in [
                    (0, 111, 70, 120),
                    (220, 111, 240, 120),
                    (0, 120, 240, 160),
                ]:
                    self.assertEqual(
                        before.crop(rect).tobytes(), full.crop(rect).tobytes()
                    )
                for state, refs in REFERENCES.items():
                    img = capture(folder, state, page)
                    self.assertEqual(digest(img.crop(BAND).tobytes())[:16], refs[i])
                    self.assertEqual(occupancy(img, empty), info["mascaras"][state][i])
                again = capture(folder, "continue", page)
                self.assertEqual(
                    full.crop(STRIP).tobytes(), again.crop(STRIP).tobytes()
                )
            for case, events in info["entradas"].items():
                self.assertEqual(
                    [(k, p) for k, p, _ in events],
                    [
                        (0, 0),
                        (256, 1),
                        (256, 2),
                        (256, 0),
                        (512, 2),
                        (512, 1),
                        (512, 0),
                        (4, 1),
                        (4, 2),
                        (4, 0),
                    ],
                )
                for _, page, expected in events:
                    image = capture(folder, case, PAGES[page])
                    self.assertEqual(digest(image.crop(STRIP).tobytes()), expected)

    def test_save_without_movement_or_flag_changes(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            info = json.loads((folder / "resultado.json").read_bytes())
            with ZipFile(PROOF.parent / "plantas-235/provas.zip") as archive:
                seed = archive.read(f"{ed}/lados/foto11.sav")
            saved = (folder / "cartao.sav").read_bytes()
            self.assertEqual(digest(seed), info["foto11"])
            self.assertEqual(digest(saved), info["save"])
            self.assertNotEqual(seed, saved)
            a, b = map(latest_save_block, (seed, saved))
            for data in (a, b):
                self.assertEqual(struct.unpack_from("<hhBB", data), (22, 52, 87, 3))
            self.assertEqual(a[0x1E30:0x2198], b[0x1E30:0x2198])
