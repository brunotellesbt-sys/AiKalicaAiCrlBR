"""Regressões do Atlas e da passagem norte, nas duas ROMs entregues."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys
import unittest

from PIL import Image

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-atlas-petalburg"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/atlas-petalburg"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from atlas_journey import chart, palette, read
from campanha import Campaign
from mapa import terrain

ART = run_path(str(PACK / "simbolos.py"))
BUILD = run_path(str(PACK / "montar.py"))


class AtlasTest(unittest.TestCase):
    def test_signs_and_pacifidlog(self):
        normal, hard = (rom_at_layer(ROOT, ed, PACK.name) for ed in ("Normal", "Hard"))
        self.assertEqual(palette(normal), palette(hard))
        self.assertEqual(palette(normal)[45:48], [0, 0, 0])
        self.assertEqual(palette(normal)[24:27], [148, 74, 32])
        with (
            Image.open(BytesIO(chart(normal))) as expected,
            Image.open(PACK / "atlas.png") as preview,
        ):
            self.assertEqual(preview.size, expected.size)
            self.assertEqual(preview.tobytes(), expected.tobytes())
        cities = list(ART["borders"](normal))
        self.assertEqual(len(cities), 34)
        for z in (1, 2):
            a = read(normal, z)
            self.assertEqual(a, read(hard, z))

            def cell(x, y, color):
                for j in range(z):
                    start = (y * z + j) * 224 * z + x * z
                    self.assertEqual(list(a[start : start + z]), [color] * z, (z, x, y))

            for key, x, y, w, h in cities:
                for j in range(h):
                    for i in range(w):
                        edge = min(i, j, w - i - 1, h - j - 1) == 0
                        cell(
                            x + i,
                            y + j,
                            15 if edge else 9 if key in ART["TOWNS"] else 13,
                        )
            for x, y in ART["WEST"]["PORTS"]:
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        cell(x + i, y + j, 2 if i == j == 0 else 14)
            for x in range(84, 93):
                cell(x, 98, 2)
            for x in range(96, 101):
                cell(x, 99, 2)
            # Contar o topo de cada abertura. A base pode encostar no
            # contorno preto de uma ilha ou cidade vizinha.
            width = 224 * z
            tip = bytes([8] + [15] * z + [8])
            arches = sum(
                a[i - width] == 8 and a[i - 1 : i + z + 1] == tip
                for i in range(width, len(a))
            )
            self.assertEqual(arches, 57)

    def test_channel(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            parent = BUILD["parent"](rom, ed)
            self.assertEqual(BUILD["install"](parent, ed), rom)
            self.assertEqual(read(parent, 1)[98 * 224 + 92], 1)
            game = Campaign(rom)
            proof = json.loads((PROOF / ed / "trajeto.json").read_bytes())
            self.assertEqual(proof["rom"], sha256(rom).hexdigest())
            self.assertEqual(len(proof["passos"]), 68)
            self.assertEqual(proof["passos"][-1][1:], proof["inicio"])
            self.assertEqual(proof["retomada"]["estado"], [0x5E10, 9, 3, 8])
            for g, n, x, first, last in BUILD["CHANNEL"]:
                layout = game.layouts[game.lids[g, n]]
                width, _, grid, *_ = terrain(rom, layout)
                if (g, n) in ((93, 93), (94, 28)):
                    _, _, old, *_ = terrain(parent, layout)
                    barrier = first if g == 93 else last
                    self.assertEqual(
                        unpack_from("<5H", old, (barrier * width + x) * 2),
                        (0x15F9,) * 5,
                    )
                for y in range(first, last + 1):
                    offset = (y * width + x - 1) * 2
                    self.assertEqual(
                        unpack_from("<7H", grid, offset),
                        (0x15F9,) + (0x1170,) * 5 + (0x15F9,),
                    )
