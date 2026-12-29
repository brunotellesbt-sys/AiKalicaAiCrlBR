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
        self.assertEqual(len(preview), 40 * 8 * 2)
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                rom = rom_at_layer(ROOT, edition, MOD.name)
                original = build["parent"](rom, edition)
                self.assertEqual(build["install"](original, edition), rom)
                game, base = Campaign(rom), Campaign(original)
                self.assertEqual(build["apply_view"](base, preview), rom)

                # Só oito registros de seis bytes das duas câmeras podem mudar.
                restored = bytearray(rom)
                changed = []
                for key, dx, dy in build["CAMERAS"]:
                    rows = list(build["bands"](game, key))
                    border = unpack_from("<4H", game.layout(game.lids[key])[2])
                    for _, _, end in rows:
                        restored[end - 4 : end + 2] = original[end - 4 : end + 2]
                    for bounds, _, end in build["bands"](base, key):
                        if rom[end - 4 : end + 2] != original[end - 4 : end + 2]:
                            changed.append((key, bounds))
                    for y in range(100, 108):
                        for x in range(max(9, -7 - dx), 40):
                            if y == 100:
                                expected = (
                                    [0xCE] * 3 + [0xD8] + [0xD9] * 25 + [0xDA, 1]
                                )[x - 9]
                            elif y == 101 and x >= 12:
                                expected = 0x0E
                            else:
                                expected = 0xC7 if (x + y) % 2 else 0xC6
                            self.assertEqual(
                                build["tile"](game, rows, x + dx, y + dy, border),
                                expected,
                                (key, x, y),
                            )
                self.assertTrue(restored == original)
                self.assertEqual(len(changed), 8)
                for key, (a, b, lo, hi) in changed:
                    if key == (0, 35):
                        self.assertTrue(14 <= a <= b <= 39 and 100 <= lo <= hi <= 103)
                    else:
                        self.assertTrue(-7 <= a <= b < 0 and 21 <= lo <= hi <= 23)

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
                    for x in (14, 19, 26, 33):
                        self.assertEqual(proof[tag][f"lago{x}"], [0, 35, x, 99, True])
                self.assertEqual(
                    proof["depois"]["margem"], [[0, 35, x, 99] for x in range(12, 39)]
                )
                # As sete colunas em comum se deslocam um tile na travessia.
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
                            images.add(im.crop((x, 104, x + 112, 160)).tobytes())
                self.assertEqual(len(images), 1)
