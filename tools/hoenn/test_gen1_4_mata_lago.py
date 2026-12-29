"""Proteger a margem sul da Rota 120 e a visão a partir da Rota 121."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-mata-lago"
build = run_path(str(MOD / "montar.py"))
Campaign = build["Campaign"]


class LakeTrees(TestCase):
    def test_background_only(self):
        preview = (MOD / "fundo.bin").read_bytes()
        self.assertEqual(len(preview), 48 * 8 * 2)
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                original = build["parent"](rom, edition)
                self.assertEqual(build["install"](original, edition), rom)
                game, base = Campaign(rom), Campaign(original)
                self.assertEqual(build["apply_view"](base, preview), rom)

                # Só quatro blocos vazios, as antigas estampas de árvores
                # e os registros locais de fundo podem ter mudado.
                restored = bytearray(rom)
                start = build["pointer"](original, build["BANK"] + 12)
                for slot in (0x1A2, 0x1B6, 0x1E3, 0x13F):
                    pos = start + 16 * slot
                    self.assertEqual(original[pos : pos + 16], bytes(16))
                    restored[pos : pos + 16] = bytes(16)
                refs = set()
                for key, dx, dy in build["CAMERAS"]:
                    rows = list(build["bands"](game, key))
                    border = unpack_from("<4H", game.layout(game.lids[key])[2])
                    for (a, b, lo, hi), ref, end in build["bands"](base, key):
                        if 100 + dy <= lo <= hi <= 107 + dy and b <= 45 + dx:
                            restored[end - 4 : end + 2] = original[end - 4 : end + 2]
                            if 101 + dy <= lo <= 103 + dy:
                                refs.add(ref)
                    for y in range(100, 108):
                        for x in range(max(9, -7 - dx), 48):
                            if y == 100:
                                expected = (
                                    [0xCE] * 3
                                    + [0xD8]
                                    + [0xD9] * 25
                                    + [
                                        0x1A2,
                                        0x1B6,
                                        0x1E3,
                                        0x7D,
                                        0x71,
                                        0x13F,
                                        0x7D,
                                        0x71,
                                        0x75,
                                        0x190,
                                    ]
                                )[x - 9]
                            elif x >= 40:
                                expected = [0x70] + [0x71] * 5 + [0x75, 0x190]
                                expected = expected[x - 40]
                            elif y == 101 and x >= 12:
                                expected = 0x0E
                            else:
                                expected = 0xC7 if (x + y) % 2 else 0xC6
                            self.assertEqual(
                                build["tile"](game, rows, x + dx, y + dy, border),
                                expected,
                                (key, x, y),
                            )
                self.assertEqual(len(refs), 3)
                for ref in refs:
                    at = build["DIRECTORY"] + ref
                    restored[at : at + 8] = original[at : at + 8]
                for key in build["coast"]["BANDS"]:
                    if key not in (build["WEST"], build["EAST"]):
                        self.assertTrue(
                            refs.isdisjoint(r for _, r, _ in build["bands"](game, key))
                        )
                self.assertTrue(restored == original)

    def test_walk_and_continue(self):
        for edition in ("Normal", "Hard"):
            with (
                self.subTest(edition=edition),
                ZipFile(MOD / "provas" / f"{edition}.zip") as z,
            ):
                proof = json.loads(z.read("teste.json"))
                rom = rom_at_layer(ROOT, edition, MOD.name)
                old = build["parent"](rom, edition)
                for tag, data in [("antes", old), ("depois", rom)]:
                    self.assertEqual(proof[tag]["sha256"], sha256(data).hexdigest())
                    for x in (14, 19, 26, 33, 36):
                        self.assertEqual(proof[tag][f"lago{x}"], [0, 35, x, 99, True])
                self.assertEqual(
                    proof["depois"]["margem"], [[0, 35, x, 99] for x in range(12, 39)]
                )
                # Alinhar a câmera pelo deslocamento de 16 px. Incluir a
                # curva da água, a sombra e os dois degraus da encosta.
                images = set()
                for prefix in ("", "continue-", "legado-"):
                    for label, x, point in [
                        ("121", 0, [0, 36, 0, 19, False]),
                        ("120", 16, [0, 35, 39, 99, False]),
                        ("volta", 0, [0, 36, 0, 19, False]),
                    ]:
                        name = prefix + label
                        self.assertEqual(proof["depois"][name], point)
                        with Image.open(BytesIO(z.read(f"{name}-depois.png"))) as im:
                            self.assertEqual(im.size, (240, 160))
                            images.add(im.crop((x, 88, x + 224, 160)).tobytes())
                            shadow = im.getpixel((x + 88, 86))
                            self.assertNotEqual(shadow, im.getpixel((x + 84, 86)))
                            for y in range(87, 103):
                                self.assertEqual(im.getpixel((x + 88, y)), shadow)
                self.assertEqual(len(images), 1)
