"""O banco do porto precisa manter a aparência e a colisão de Meadow."""

from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-porto-ilha"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer, terrain
from bancos import bank


class PortoIlha(TestCase):
    def test_meadow(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                old = build["parent"](rom, ed)
                self.assertEqual(build["install"](old, ed), rom)
                game = Campaign(rom)
                meadow = game.layouts[650]
                shared = pointer(rom, meadow + 20)
                self.assertEqual(shared, pointer(rom, game.layouts[636] + 20))
                before = bank(old, pointer(old, meadow + 20), 384, True, 152)
                after = bank(rom, shared, 384, True, 179)

                width, _, grid, *_ = terrain(rom, meadow)
                for y in (21, 22, 24, 25, 26, 27, 28):
                    self.assertEqual(
                        unpack_from("<H", grid, 2 * y * width)[0], build["WATER"]
                    )
                ids = {v & 1023 for v, in iter_unpack("<H", grid)}
                for n in ids:
                    if n < 640:
                        continue
                    offset = (n - 640) * 16
                    for idx, start, size in ((1, offset, 16), (2, offset // 4, 4)):
                        self.assertEqual(
                            before[idx][start : start + size],
                            after[idx][start : start + size],
                            hex(n),
                        )
                    for part in unpack_from("<8H", before[1], offset):
                        tile, color = part & 1023, part >> 12
                        if tile >= 640:
                            i = (tile - 640) * 32
                            self.assertEqual(
                                before[0][i : i + 32], after[0][i : i + 32], hex(n)
                            )
                        if color >= 7:
                            a, b = before[3] + color * 32, after[3] + color * 32
                            self.assertEqual(old[a : a + 32], rom[b : b + 32], hex(n))
