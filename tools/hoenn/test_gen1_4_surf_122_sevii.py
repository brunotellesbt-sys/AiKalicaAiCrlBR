"""Conexões, GPS, retorno à praia e permanência da Mirage Island nas duas edições."""

import json
import sys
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
PACK = ROOT / "mods/hoenn/gen1-4-surf-122-sevii"
BUILD = run_path(str(PACK / "montar.py"))
sys.path.insert(0, str(ROOT / "tools/porymap"))
import itertools

from atlas_journey import chart, read
from campanha import Campaign
from mapa import pointer, terrain

PATH, SEA, ISLAND, PYRE = (37, 56), (95, 95), (0, 45), (0, 37)


class SurfTest(TestCase):
    def test_both_editions(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                raw = rom_at_layer(ROOT, edition, PACK.name)
                old = BUILD["parent"](raw, edition)
                self.assertEqual(BUILD["install"](old, edition), raw)
                current, prior = Campaign(raw), Campaign(old)

                def grid(k, game=current, rom=raw):
                    return terrain(rom, game.layouts[game.lids[k]])[:3]

                self.assertEqual(grid(PYRE), grid(PYRE, prior, old))
                for k in (PATH, SEA, ISLAND):
                    a, b = prior.map(k), current.map(k)
                    old_links, new_links = a.pop("connections"), b.pop("connections")
                    self.assertEqual(a, b)
                    if k == ISLAND:
                        self.assertEqual(old_links, new_links)
                        continue
                    direction, delta, other = BUILD["CHANNEL"][k]
                    self.assertEqual(
                        new_links,
                        old_links
                        + [
                            {
                                "direction": direction,
                                "offset": delta,
                                "map": current.ids[other],
                            }
                        ],
                    )
                width, height, path = grid(PATH)
                self.assertEqual((width, height), (56, 100))
                original = grid(PATH, prior, old)[2]
                for y in range(height):
                    self.assertEqual(
                        path[112 * y : 112 * y + 48], original[y * 48 : y * 48 + 48]
                    )
                for y in range(41, 46):
                    self.assertEqual(
                        unpack_from("<32H", path, 112 * y + 48), (0x112B,) * 32
                    )
                sea = grid(SEA)[2]
                self.assertEqual(
                    sum(a != b for a, b in zip(sea, grid(SEA, prior, old)[2])), 10
                )
                for y in range(9, 16):
                    self.assertEqual(
                        unpack_from("<H", sea, 16 * y)[0],
                        0x112B if 10 <= y <= 14 else 0x1643,
                    )
                self.check_island(raw, grid(ISLAND)[2], grid(ISLAND, prior, old)[2])
                self.check_atlas(raw)
                self.check_proof(raw, old, edition)

    def check_island(self, raw, island, old):
        # O observador de Pacifidlog e o evento da ilha consultam o mesmo special.
        special = pointer(raw, 0x292950 + 4 * 0xD4) - 1
        self.assertEqual(raw[special : special + 4], bytes.fromhex("01207047"))
        self.assertEqual(raw[0x2B0BCD:0x2B0BD1], bytes.fromhex("a7070102"))
        native = terrain(raw, 0x13086E8)[2]
        self.assertEqual(island[:160], old[:160])
        self.assertEqual(island[32 * 160 :], old[32 * 160 :])
        for y in range(1, 31):
            begin = 160 * y + 32
            self.assertEqual(island[begin : begin + 96], native[begin : begin + 96])
        for x in (28, 29, 58, 59):
            self.assertEqual(unpack_from("<H", island, 160 * 31 + 2 * x)[0], 0x1170)
        self.assertEqual(unpack_from("<H", island, 160 * 7 + 2 * 39)[0], 0x300D)

    def check_atlas(self, raw):
        prior = BUILD["prior"]
        p, x, y = prior["points"](raw)[ISLAND]
        self.assertEqual((x, y), (117, 96))
        label = prior["encoded"]("MIRAGE ISLAND - ROUTE 130")
        address = pointer(raw, p + 8)
        self.assertEqual(raw[address : address + len(label)], label)
        for z in (1, 2):
            pixels = read(raw, z)

            def at(x, y, *, pixels=pixels, z=z):
                return pixels[224 * z * y + x]

            for x in range(199 * z, 204 * z):
                self.assertEqual(at(x, 97 * z), 2)
            for y in range(79 * z, 84 * z):
                for x in (87 * z, 92 if z == 1 else 185):
                    self.assertEqual(at(x, y), 2)
            for y in (79 * z, 83 * z):
                self.assertEqual(at(89 * z, y), 2)
            self.assertIn(at(90 * z, 81 * z), range(3, 8))
            self.assertEqual(at(117 * z, 96 * z), 5)
        with Image.open(BytesIO(chart(raw))) as a, Image.open(PACK / "atlas.png") as b:
            self.assertEqual(a.tobytes(), b.tobytes())

    def check_proof(self, raw, old, ed):
        with ZipFile(PACK / f"provas/{ed}.zip") as z:
            result = json.loads(z.read("campo.json"))
            self.assertEqual(result["rom"], sha256(raw).hexdigest())
            self.assertEqual(result["base"], sha256(old).hexdigest())
            self.assertEqual(result["buffers"], [0] * 13)
            self.assertEqual(len(result["cameras"]), 26)
            all_steps = result["passos"]
            transitions = {
                (*a[:4], *b[:4])
                for a, b in itertools.pairwise(all_steps)
                if a[4] and b[4]
            }
            for y in range(41, 46):
                left, right = (*PATH, 55, y), (*SEA, 0, y - 31)
                self.assertIn((*left, *right), transitions)
                self.assertIn((*right, *left), transitions)
            self.assertEqual(
                result["saves"]["mirage"]["posicao"], [*ISLAND, 39, 7, False]
            )
            self.assertEqual(result["saves"]["mar"]["posicao"], [*ISLAND, 41, 31, True])
            for tag, save in result["saves"].items():
                self.assertEqual(
                    sha256(z.read(tag + ".sav")).hexdigest(), save["sha256"]
                )
            for tag, pin in (
                ("oeste", [87, 81]),
                ("leste", [92, 81]),
                ("mar", [203, 97]),
                ("mirage", [117, 96]),
            ):
                self.assertEqual(result["atlas"][tag][1], pin)
                for scale in (1, 2):
                    with Image.open(BytesIO(z.read(f"{tag}-{scale}x.png"))) as photo:
                        self.assertEqual(photo.size, (240, 160))
