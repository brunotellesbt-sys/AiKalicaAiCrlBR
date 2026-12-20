"""Proteger os três patamares do porto e a travessia de Two Island."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack
import sys
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "mods/hoenn/gen1-4-encosta"
PROOFS = ROOT / "Aqui/ia5-camaras-e-treino/encosta"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, terrain

BUILD = run_path(str(LAYER / "montar.py"))


class Encosta(TestCase):
    def test_porto(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                raw = rom_at_layer(ROOT, edition, LAYER.name)
                old = BUILD["parent"](raw, edition)
                self.assertEqual(BUILD["install"](old, edition), raw)
                game = Campaign(raw)
                for lid, count in ((633, 34), (641, 12)):
                    layout = game.layouts[lid]
                    w, h, grid, *_ = terrain(raw, layout)
                    ow, oh, previous, *_ = terrain(old, layout)
                    self.assertEqual((w, h), (ow, oh))
                    changes = [
                        a ^ b
                        for a, b in zip(
                            unpack(f"<{w * h}H", grid), unpack(f"<{w * h}H", previous)
                        )
                        if a != b
                    ]
                    self.assertEqual(len(changes), count)
                    self.assertTrue(all(delta < 1024 for delta in changes))

                layout = game.layouts[633]
                self.assertEqual(terrain(old, layout)[-1], (2, 2))
                w, h, _, border, _, dims = terrain(raw, layout)
                self.assertEqual((w, h, dims), (48, 20, (64, 36)))
                tiles = unpack("<2304H", border)
                self.assertEqual(
                    tiles[20 * 64 : 20 * 64 + 19], (0x243,) * 16 + (0x3DF, 0x73, 0x7B)
                )
                self.assertEqual(
                    tiles[21 * 64 + 16 : 21 * 64 + 19], (0x3DF, 0x7B, 0x7C)
                )
                self.assertEqual(tiles[22 * 64 + 16 : 22 * 64 + 18], (0x3DC, 0x3DD))
                trip = json.loads((PROOFS / edition / "trajeto.json").read_text())
                self.assertEqual(trip["rom"], sha256(raw).hexdigest())
                steps = trip["passos"]
                self.assertEqual(len(steps), 46)
                self.assertTrue(all(s[-1] == 8 for s in steps))
                self.assertEqual(steps[22], ["R", 0x250D, 15, 19, 8])
                self.assertEqual(steps[-1][1:], trip["partida"])
                self.assertEqual(trip["partida"], [0x5F23, 6, 4, 8])
