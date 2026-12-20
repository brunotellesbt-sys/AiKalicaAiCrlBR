"""Six Island e Water Path voltam às grades pré-317, com o traço do Atlas."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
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
                # A tabela do #322 também tem entradas manuais do porto da Ilha 5.
                start = shore["TABLE"]
                count = unpack_from("<I", before, start)[0]
                records = [before[start+4*i:start+4*i+4] for i in range(1, count+1)]
                removed = {bytes((y+7, 14, 24, 94)) for y in range(12, 15)}
                self.assertTrue(removed.issubset(records))
                kept = b"".join(row for row in records if row not in removed)
                table = pack("<I", count-3) + kept
                self.assertEqual(raw[start:0x47A400], table.ljust(0x47A400-start, b"\0"))
                # O novo Continue deve passar pelo #322 antes de chegar ao #320.
                self.assertEqual(before[0x46E036:0x46E03A], build["common"]["call"](0x47B900, 0x46E036))
                self.assertEqual(raw[0x46E036:0x46E03A], build["common"]["call"](0x47AA00, 0x46E036))
                self.assertIn(pack("<I", 0x0847B901), raw[0x47AA00:0x47AC00])
                self.assertEqual(raw[0x520000:0x522000], before[0x520000:0x522000])
                self.assertEqual(ports["grid"](game, (37, 13)), ports["grid"](old, (37, 13)))
                self.assertEqual(raw[0x47AC00:0x47BA00], before[0x47AC00:0x47BA00])
                self.assertEqual(raw[0x47A400:build["CODE"]], original[0x47A400:build["CODE"]])
                for zoom in (1, 2):
                    pixels = read(raw, zoom)
                    self.assertEqual(pixels, read(before, zoom))
                    # As únicas diferenças com a referência pré-317 vêm do #324.
                    allowed = {(64, 47), (138, 27), (138, 28), (138, 29)} if zoom == 1 else (
                        {(x, y) for x in (128, 129) for y in (94, 95)}
                        | {(x, y) for x in (276, 277) for y in range(55, 60)}
                    )
                    width = 224 * zoom
                    changes = {
                        (i % width, i // width): (a, b)
                        for i, (a, b) in enumerate(zip(read(original, zoom), pixels, strict=True))
                        if a != b
                    }
                    self.assertEqual(changes, dict.fromkeys(allowed, (1, 2)))
                    for y in range(97 * zoom, 98 * zoom):
                        start = 224 * zoom * y + 199 * zoom
                        self.assertEqual(pixels[start:start+5*zoom], bytes([2]) * (5*zoom))
                with ZipFile(PROOF / (edition + ".zip")) as proof:
                    log = json.loads(proof.read("campo.json"))
                    for tag in ("ponte", "terra", "canal", "sul"):
                        self.assertEqual(len(proof.read(tag + ".sav")), 131072)
                    for scale in ("1x", "2x"):
                        self.assertEqual(proof.read(f"antes-atlas-{scale}.png"),
                                         proof.read(f"depois-atlas-{scale}.png"))
                self.assertEqual(log["roms"], [sha256(r).hexdigest() for r in (before, raw)])
                self.assertEqual(log["atlas"]["depois-atlas"][1], [198, 97])
                self.assertEqual(log["atlas"]["rota-72"][1], [203, 97])
                self.assertEqual(log["continue-sul"], [[37, 18, 15, 28], True])
                self.assertEqual(log["continue-terra"], [[37, 56, 7, 78], False])
                for tag in ("ponte", "canal"):
                    self.assertEqual(log["continue-" + tag], [[37, 56, 13, 78], True])
