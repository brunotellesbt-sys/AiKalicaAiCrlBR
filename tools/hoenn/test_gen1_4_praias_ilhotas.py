"""Verificar o desenho das praias e as permissões nas duas ROMs."""

from pathlib import Path
from runpy import run_path
from struct import unpack_from
import unittest

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-praias-ilhotas"
BUILD = run_path(str(MOD / "montar.py"))
from campanha import Campaign, terrain


class Ilhotas(unittest.TestCase):
    def test_praias(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                final = rom_at_layer(ROOT, ed, MOD.name)
                base = BUILD["parent"](final, ed)
                self.assertEqual(BUILD["install"](base, ed), final)
                old, new = Campaign(base), Campaign(final)
                blocks, edits = BUILD["plan"](old)
                self.assertEqual(len(edits), 18)
                table = dict(BUILD["groups"](final[BUILD["TABLE"]:BUILD["LIMIT"]]))
                for label, changes in edits.items():
                    key = tuple(map(int, label.split(".")))
                    self.assertEqual(new.map(key), old.map(key))
                    lid = new.lids[key]
                    w, h, cells, *_ = terrain(final, new.layouts[lid])
                    grid = unpack_from(f"<{w*h}H", cells)
                    for x, y, before, after in changes:
                        self.assertEqual(grid[y*w+x], after)
                        if before >> 12 == 1:
                            self.assertEqual(key, (90, 64))
                            self.assertIn((x, y), BUILD["NORTH"])
                            self.assertEqual(before, 0x112B)
                        self.assertEqual(after >> 10, 12)  # Andável, elevação 3.
                        # O cache antigo deve chegar ao mesmo bloco em todo Continue.
                        for value in (before, after):
                            for a, b, src, dest in table[key]:
                                if (a, b, src) == (x, y, value):
                                    value = dest
                            self.assertEqual(value, after)
                    grass = {i for i, t in enumerate(grid) if t == 0x300D}
                    if key in BUILD["PATCHES"] or key in BUILD["GROVES"]:
                        self.assertTrue(grass, label)
                    if key == (90, 66):
                        self.assertIn(13*w + 16, grass)
                    for i in grass:
                        for dx, dy in BUILD["CORNERS"]:
                            for j in (i+dx, i+dy*w, i+dx+dy*w):
                                self.assertEqual(grid[j] >> 12, 3, (label, i, j))
                    while grass:
                        todo = [grass.pop()]
                        size = 0
                        while todo:
                            i = todo.pop()
                            size += 1
                            for j in (i-1, i+1, i-w, i+w):
                                if j in grass:
                                    grass.remove(j)
                                    todo.append(j)
                        self.assertGreater(size, 4, label)
                for (_, words, attr), mid in blocks.items():
                    self.assertIn(attr, (0x17, 0x21), (ed, mid, words))


if __name__ == "__main__":
    unittest.main()
