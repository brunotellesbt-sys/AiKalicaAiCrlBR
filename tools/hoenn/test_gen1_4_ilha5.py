"""Conferir o contorno nos dois lados das divisas e o cais de Vermilion."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-ilha5"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer, terrain


class Ilha5(TestCase):
    def test_portos(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                old = build["parent"](rom, ed)
                self.assertEqual(build["install"](old, ed), rom)
                g = Campaign(rom)

                def row(k, y):
                    w, h, grid, *_ = terrain(rom, g.layouts[g.lids[k]])
                    return unpack_from(f"<{w}H", grid, 2 * y * w)

                reef, sea = 0x1643, 0x112B
                # Unir o canal à ilha sem duplicar a linha no encontro dos mapas.
                self.assertEqual(row((95, 80), 7)[9:] + row((92, 90), 7), (sea,) * 18)
                self.assertEqual(row((93, 0), 0), (reef,) + (sea,) * 18 + (reef,) * 5)
                self.assertEqual(row((93, 1), 0) + row((92, 52), 56)[:28], (reef,) * 31)
                self.assertFalse(any(v == reef for v in row((37, 16), 19)[:11]))
                self.assertEqual(
                    [row((37, 16), y)[0] for y in range(1, 13)], [reef] * 12
                )
                self.assertEqual(
                    row((37, 5), 31)[32:37], (0x11CE, 0x15CE, 0x15CE, 0x15CE, 0x11CE)
                )
                for a, b, off in [((37, 16), (92, 90), 12), ((92, 90), (37, 16), -12)]:
                    self.assertEqual(
                        [
                            e["offset"]
                            for e in g.map(a)["connections"]
                            if e["map"] == g.ids[b]
                        ],
                        [off],
                    )
                # Os mesmos dois objetos da ilha em coordenadas locais.
                for k, (dx, dy) in build["ORIGINS"].items():
                    events = pointer(rom, g.headers[k] + 4)
                    objects = pointer(rom, events + 4)
                    clones = []
                    for i in range(rom[events]):
                        p = objects + 24 * i
                        if rom[p + 3] == 255:
                            x, y = unpack_from("<hh", rom, p + 4)
                            clones.append(
                                (
                                    x + dx,
                                    y + dy,
                                    rom[p + 8],
                                    *unpack_from("<HH", rom, p + 12),
                                )
                            )
                    self.assertEqual(clones, [(8, 17, 4, 16, 37), (4, 18, 5, 16, 37)])
                with ZipFile(MOD / "provas" / f"{ed}.zip") as z:
                    evidence = json.loads(z.read("campo.json"))
                self.assertEqual(evidence["antes"], sha256(old).hexdigest())
                self.assertEqual(evidence["depois"], sha256(rom).hexdigest())
                self.assertEqual(evidence["linha"], "#" * 15)
                self.assertEqual(evidence["resort"], ".." + "#" * 13)
                self.assertEqual(evidence["sul-antes"], 0)
                self.assertGreater(evidence["sul-continue"], 150)
