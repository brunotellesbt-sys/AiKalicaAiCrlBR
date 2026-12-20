"""Acesso ao nadador da Sea 31, incluindo o save anterior à abertura."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from unittest import TestCase
from zipfile import ZipFile
import json
import sys

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "mods/hoenn/gen1-4-nadador"
BUILD = run_path(str(P / "montar.py"))
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, terrain

KEY = (90, 66)


class Nadador(TestCase):
    def test_divisoria(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, P.name)
            base = BUILD["parent"](raw, ed)
            self.assertEqual(BUILD["install"](base, ed), raw)
            old, new = Campaign(base), Campaign(raw)
            previous = old.map(KEY)
            (actor,) = previous["object_events"]
            self.assertEqual(
                (actor["script"], actor["x"], actor["y"]), ("JourneyScript_083E6C35", 10, 9)
            )
            actor["x"] = 5
            self.assertEqual(new.map(KEY), previous)
            w, h, grid, *_ = terrain(base, old.layouts[old.lids[KEY]])
            expected = bytearray(grid)
            for y in range(10, 17):
                pos = 2 * (y * w + 6)
                self.assertEqual(unpack_from("<H", grid, pos)[0], 0x1643)
                pack_into("<H", expected, pos, 0x112B)
            self.assertEqual(terrain(raw, new.layouts[new.lids[KEY]])[2], expected)

            def at(x, y):
                return unpack_from("<H", expected, 2 * (y * w + x))[0]

            self.assertEqual(at(6, 9), 0x1643)
            for y in range(17):
                self.assertEqual(at(0, y), 0x1643)
                self.assertEqual(at(3, y), 0x112B)
            for y in range(9, 12):
                for x in (4, 5):
                    self.assertEqual(at(x, y), 0x112B)
            for x in range(1, 11):
                self.assertEqual(at(x, 11), 0x112B)

    def test_encontro_mgba(self):
        manifest = json.loads((P / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with ZipFile(P / "provas" / (ed + ".zip")) as z:
                d = json.loads(z.read("campo.json"))
                self.assertEqual(d["rom"], manifest[ed]["rom_sha256"])
                self.assertEqual(d["origem"], manifest[ed]["parent_sha256"])
                self.assertEqual(d["treinador"], 0x5E8)
                actors = d["atores"]
                self.assertEqual(actors["antes"], [[5, 11], [10, 9]])
                self.assertEqual(actors["continue"], [[5, 11], [4, 9]])
                self.assertEqual(actors["ocupado"], [[5, 9], [4, 9]])
                self.assertEqual(actors["aproximacao"], [[4, 11], [4, 10]])
                self.assertEqual(actors["entrada"], [[3, 9], [5, 9]])
                self.assertEqual(actors["retorno"], [[3, 10], [5, 9]])
                for y in range(10, 17):
                    self.assertIn([6, y], d["percurso"])
                self.assertIn([10, 11], d["percurso"])
                for stem in ("antigo", "ocupado", "abertura"):
                    self.assertEqual(sha256(z.read(stem + ".sav")).hexdigest(), d["saves"][stem])
                for stem in ("antes", "continue", "batalha"):
                    self.assertTrue(z.read(stem + ".png").startswith(b"\x89PNG"))
