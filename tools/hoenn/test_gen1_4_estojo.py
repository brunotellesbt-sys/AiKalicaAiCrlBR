"""Cartão das duas ROMs, posição das insígnias, troca de página e novo SAVE."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import struct
import unittest
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import before_estuary, rom_at_layer

from test_lavender_save_migration import latest_save_block

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-estojo"
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/estojo-alinhado"
M = run_path(str(PACK / "montar.py"))
PAGES = ("hoenn", "kanto", "extras")
SLOTS = [(x, 120, x + 16, 136) for x in range(32, 216, 24)]
STRIP = (16, 111, 224, 149)
COUNT = (86, 111, 197, 120)
# Recortes conferidos na ordem Hoenn, Kanto e Extras. Incluem o total de
# 24, 5 ou 0. O relógio e o retrato não fazem parte dessas referências.
LABELS = {
    "completo": ("db9e8cd48bede77038", "5298d156a3cf4116a3", "8e60f709c8162eebc0"),
    "parcial": ("8068c42f0b9f1da05f", "a7aed35260e15481a3", "34a4c2612e2bfd374a"),
    "vazio": ("dd0ec045e60f39dcbc", "df089f30f67ab01177", "9c27147754ce7fa1fe"),
}


def digest(data):
    return sha256(data).hexdigest()


def capture(folder, name, page):
    with Image.open(folder / f"{name}-{page}.png") as image:
        return image.convert("RGB")


def occupancy(image, empty):
    return sum(
        1 << i
        for i, rect in enumerate(SLOTS)
        if image.crop(rect).tobytes() != empty.crop(rect).tobytes()
    )


class BadgeCase(unittest.TestCase):
    def test_only_card_instructions(self):
        prior = json.loads((PACK.parent / "gen1-4-recuo/manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            rom = before_estuary(ROOT, ed)
            base = M["parent"](rom, ed)
            self.assertEqual(digest(base), prior[ed]["rom_sha256"])
            self.assertEqual(M["install"](base, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            before, end = 0x22E854, 0x22EAA0
            self.assertEqual(rom[:before], base[:before])
            self.assertEqual(rom[end:], base[end:])
            self.assertEqual(len(rom), 0x2000000)
            expected = {0x22E868, 0x22E870, 0x22E871, 0x22E8CA, 0x22E8CB}
            expected.update(
                start + k
                for start in (0x22E934, 0x22EA3A)
                for k in (0, 4, 6, 8, 14, 26, 38)
            )
            self.assertEqual(
                {i for i in range(before, end) if rom[i] != base[i]}, expected
            )
            damaged = bytearray(base)
            damaged[0x22E868] ^= 1
            with self.assertRaises(ValueError):
                M["transform"](damaged)

    def test_recorder_accepts_card_and_integrated_pair(self):
        recover = run_path(str(PROOF / "gravar.py"))["card_pair"]
        for ed in ("Normal", "Hard"):
            integrated = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            estuary = rom_at_layer(ROOT, ed, "gen1-4-foz")
            card = before_estuary(ROOT, ed)
            old = M["parent"](card, ed)
            camera = rom_at_layer(ROOT, ed, "gen1-4-camera-114")
            for data in (integrated, camera, estuary, card):
                previous, current = recover(data, ed)
                self.assertEqual(digest(previous), digest(old))
                self.assertEqual(digest(current), digest(card))
                damaged = bytearray(data)
                damaged[0x22E868] ^= 1
                with self.assertRaises(ValueError):
                    recover(damaged, ed)

    def test_boxes_and_counter(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            for i, page in enumerate(PAGES):
                with self.subTest(edition=ed, page=page):
                    old, full, again, partial, empty = [
                        capture(folder, k, page)
                        for k in ("antes", "completo", "continue", "parcial", "vazio")
                    ]
                    # A tela antiga tem 24 insígnias, mas os oito quadros estão vazios.
                    self.assertEqual(occupancy(old, empty), 0)
                    self.assertNotEqual(
                        old.crop((32, 104, 216, 111)).tobytes(),
                        full.crop((32, 104, 216, 111)).tobytes(),
                    )
                    self.assertEqual(occupancy(full, empty), 255)
                    self.assertEqual(occupancy(partial, empty), (129, 72, 2)[i])
                    self.assertEqual(
                        full.crop(STRIP).tobytes(), again.crop(STRIP).tobytes()
                    )
                    for rect in SLOTS:
                        self.assertIn(
                            partial.crop(rect).tobytes(),
                            (empty.crop(rect).tobytes(), full.crop(rect).tobytes()),
                        )
                    for name, image in [
                        ("completo", full),
                        ("parcial", partial),
                        ("vazio", empty),
                    ]:
                        self.assertEqual(image.size, (240, 160))
                        self.assertEqual(
                            digest(image.crop(COUNT).tobytes())[:18], LABELS[name][i]
                        )
                        # A moldura inferior e o tempo permanecem livres.
                        for rect in [(0, 136, 240, 160), (16, 98, 224, 111)]:
                            self.assertEqual(
                                image.crop(rect).tobytes(), empty.crop(rect).tobytes()
                            )

    def test_saved_card_and_buttons(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            info = json.loads((folder / "resultado.json").read_bytes())
            row = M["metadata"](ed)
            self.assertEqual(info["edicao"], ed)
            self.assertEqual(info["antes"], row["parent_sha256"])
            self.assertEqual(info["rom"], row["rom_sha256"])
            with ZipFile(PROOF.parent / "plantas-235/provas.zip") as archive:
                source = archive.read(f"{ed}/lados/foto11.sav")
            after = (folder / "cartao.sav").read_bytes()
            self.assertEqual(digest(source), info["foto11"])
            self.assertEqual(digest(after), info["save"])
            self.assertNotEqual(digest(source), digest(after))
            first, last = map(latest_save_block, (source, after))
            for block in (first, last):
                self.assertEqual(struct.unpack_from("<hhBB", block), (22, 52, 87, 3))
            self.assertEqual(first[0x1E30:0x2198], last[0x1E30:0x2198])
            self.assertEqual(
                set(info["entradas"]),
                {"antes", "completo", "continue", "parcial", "vazio"},
            )
            for name, events in info["entradas"].items():
                self.assertEqual(
                    [(k, p) for k, p, _ in events],
                    [(0, 0), (256, 1), (256, 2), (256, 0), (512, 2), (4, 0)],
                )
                for key, page, expected in events:
                    img = capture(folder, name, PAGES[page])
                    self.assertEqual(digest(img.crop(STRIP).tobytes()), expected)
