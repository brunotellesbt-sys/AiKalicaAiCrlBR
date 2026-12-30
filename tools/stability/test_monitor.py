"""Controles negativos do Game Stability, inclusive respostas inválidas do mGBA."""
import json
from unittest import TestCase
from unittest.mock import Mock

from registry import FILE, NATIVE, events, ranges, validate
from run import HEAD, ROOT, SIZE, START, TEMP, heap, stable


class Monitor(TestCase):
    def test_editions(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                validate(ROOT, edition)

    def test_heap(self):
        core = Mock()
        memory = {HEAD: START, START + 4: 64, START + 12: START + 80,
                  START + 84: SIZE - 96, START + 92: START}
        core.read32.side_effect = memory.__getitem__
        core.read16.side_effect = {TEMP: 0}.__getitem__
        core.read8.side_effect = {START: 1, START + 80: 0}.__getitem__
        self.assertEqual(heap(core), dict(used=64, free=SIZE-96, largest=SIZE-96, headers=32, pending=0))
        memory[START + 12] = START
        with self.assertRaisesRegex(ValueError, "Bloco"):
            heap(core)

    def test_retained_buffers_and_growth(self):
        settled = [{"free": v, "pending": 0} for v in (300, 250, 250)]
        stable(settled)
        for row in ({"free": 250, "pending": 1}, {"free": 200, "pending": 0}):
            with self.assertRaises(ValueError):
                stable(settled + [row])

    def test_duplicates(self):
        row = dict(map="Sea120", x="5", y="8", id="1810")
        events([row, dict(row, map="Sea124", id="1811")])
        for other in (dict(row, id="1811"), dict(row, x="3")):
            with self.assertRaisesRegex(ValueError, "duplicada"):
                events([row, other])

    def test_reservations(self):
        rom = (ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba").read_bytes()
        data = json.loads(FILE.read_text())
        data[NATIVE]["requires"].append("ausente")
        with self.assertRaisesRegex(ValueError, "Dependência"):
            ranges(data, rom)
        for space in ("ROM", "RAM", "flag", "var", "trainer"):
            data = json.loads(FILE.read_text())
            row = next(r for g in data.values() for r in g["ranges"] if r["space"] == space)
            data["gen1-4-visao-surf"]["ranges"].append(dict(row, size=1))
            with self.subTest(space=space), self.assertRaisesRegex(ValueError, "Sobreposição"):
                ranges(data, rom)
        damaged = bytearray(rom)
        damaged[0x477FD0] ^= 1
        with self.assertRaisesRegex(ValueError, "Assinatura"):
            ranges(json.loads(FILE.read_text()), damaged)
