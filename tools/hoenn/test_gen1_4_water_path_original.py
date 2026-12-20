"""Six Island e Water Path voltam às grades pré-317, com o traço do Atlas."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-water-path-original"
PROOF = ROOT / "Aqui/ia6-kanto/water-path-original"
build = run_path(str(PACK / "montar.py"))
ports = build["ports"]

from atlas_journey import read
from campanha import Campaign


class OriginalPath(TestCase):
    def test_maps_and_atlas(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                raw = rom_at_layer(ROOT, edition, PACK.name)
                before = build["parent"](raw, edition)
                self.assertEqual(build["install"](before, edition), raw)
                original = build["baseline"](before, edition)
                game, old, baseline = Campaign(raw), Campaign(before), Campaign(original)
                for key in (ports["PORT"], ports["PATH"]):
                    self.assertEqual(ports["grid"](game, key), ports["grid"](baseline, key))
                    self.assertEqual(game.map(key), baseline.map(key))
                    self.assertNotEqual(ports["grid"](old, key), ports["grid"](game, key))
                for key in (ports["CANYON"], (95, 95), (37, 16), (37, 5)):
                    self.assertEqual(ports["grid"](game, key), ports["grid"](old, key))
                    self.assertEqual(game.map(key), old.map(key))
                shore = build["island"]["coast"]
                extra = {((94, 24), 7, y) for y in range(12, 15)}
                self.assertEqual(shore["bands"](game), shore["bands"](old) - extra)
                self.assertEqual(raw[0x47AC00:0x47BA00], before[0x47AC00:0x47BA00])
                self.assertEqual(raw[0x47A400:build["CODE"]], original[0x47A400:build["CODE"]])
                for zoom in (1, 2):
                    pixels = read(raw, zoom)
                    self.assertEqual(pixels, read(original, zoom))
                    for y in range(97 * zoom, 98 * zoom):
                        start = 224 * zoom * y + 199 * zoom
                        self.assertEqual(pixels[start:start+5*zoom], bytes([2]) * (5*zoom))
                with ZipFile(PROOF / (edition + ".zip")) as proof:
                    log = json.loads(proof.read("campo.json"))
                self.assertEqual(log["roms"], [sha256(r).hexdigest() for r in (before, raw)])
                self.assertEqual(log["atlas"]["depois-atlas"][1], [198, 97])
                self.assertEqual(log["atlas"]["rota-72"][1], [203, 97])
                self.assertEqual(log["continue-sul"], [[37, 18, 15, 28], True])
                self.assertEqual(log["continue-terra"], [[37, 56, 7, 78], False])
                for tag in ("ponte", "canal"):
                    self.assertEqual(log["continue-" + tag], [[37, 56, 13, 78], True])
