"""Controles negativos do Game Stability, inclusive respostas inválidas do mGBA."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from zipfile import ZipFile
from unittest import TestCase
from unittest.mock import Mock

from gen1_4_downloads import rom_at_layer
from test_gen1_4_mochila import inventory
from registry import FILE, NATIVE, events, ranges, validate
from run import FINAL_CASES, HEAD, ROOT, SIZE, START, TEMP, check_tower, first_arrival, heap, move_slot, stable


class Monitor(TestCase):
    def test_editions(self):
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                validate(ROOT, edition)

    def test_bag_tiles_and_saves(self):
        mod = ROOT / "mods/hoenn/gen1-4-reserva-mochila"
        layer = run_path(str(mod / "montar.py"))
        bank = slice(0x1FD8000, 0x1FDC000)
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                good = rom_at_layer(ROOT, ed, mod.name)
                old = layer["parent"](good, ed)
                self.assertEqual(layer["patch"](old), good)
                self.assertEqual(layer["install"](old, ed), good)
                # Isolar o banco antigo das outras rotinas que mudaram desde a reserva.
                broken = bytearray((ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes())
                broken[bank] = old[bank]
                with self.assertRaisesRegex(ValueError, "Banco gráfico"):
                    ranges(json.loads(FILE.read_text()), broken)
                self.assertEqual(good[bank], rom_at_layer(ROOT, ed, "gen1-4-cameras-376")[bank])
                self.assertEqual(unpack_from("<I", good, 0x1FDC204)[0], 0x09FD8000)
                tested = rom_at_layer(ROOT, ed, "gen1-4-visao-surf")
                with ZipFile(ROOT / f"Aqui/estabilidade-b/mochila/{ed}.zip") as z:
                    self.assertIsNone(z.testzip())
                    log = json.loads(z.read("depois/resultado.json"))
                    self.assertEqual(log["rom"], sha256(tested).hexdigest())
                    self.assertEqual(log["recebidos"], [0]*5)
                    with ZipFile(ROOT / f"Aqui/mochila/{ed}.zip") as original:
                        for step in ("premios", "todos", "retirada"):
                            path = f"depois/{step}.sav"
                            self.assertEqual(inventory(z.read(path)), inventory(original.read(path)))

    def test_move_slot(self):
        # Swampert de Lilycove e o último PP de Rock Smash na sétima luta.
        for moves, pp, expected in (
            ((133, 58, 57, 249), (20, 10, 15, 1), 3),
            ((133, 58, 57, 249), (20, 10, 15, 0), 1),
            ((57, 249, 58, 133), (15, 0, 10, 20), 2),
            ((133, 58, 57, 249), (20, 0, 15, 0), 2),
            ((133, 33, 0, 0), (0, 5, 0, 0), 1),
            ((133, 58, 57, 249), (0, 0, 0, 0), 0),
        ):
            with self.subTest(moves=moves, pp=pp):
                core = Mock()
                core.read16.side_effect = {0x020003E0 + 2*i: m for i, m in enumerate(moves)}.__getitem__
                core.read8.side_effect = {0x020003F9 + i: n for i, n in enumerate(pp)}.__getitem__
                self.assertEqual(move_slot(core), expected)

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
        settled = [{"free": v, "largest": v, "pending": 0} for v in (300, 250, 250)]
        stable(settled)
        for change in (dict(pending=1), dict(free=200, largest=200), dict(largest=125)):
            with self.assertRaises(ValueError):
                stable(settled + [dict(settled[-1], **change)])

    def test_tower_phases(self):
        with ZipFile(ROOT / "Aqui/apoio-a-fechamento-376/Hard.zip") as archive:
            for name in ("torre", "torre-espera"):
                data = json.loads(archive.read(name + "/campo.json"))
                phases = check_tower(data)
                self.assertEqual(phases["112"], 15)
                self.assertEqual(phases["111-on"] + phases["111-off"], 15)
                with self.assertRaisesRegex(ValueError, "travessias"):
                    check_tower(dict(data, rows=data["rows"][:-2]))
                for change in (dict(ptr=0x0201C3EC), dict(tasks=[1]), dict(free=104008)):
                    with self.assertRaisesRegex(ValueError, "reteve"):
                        check_tower(dict(data, end=dict(data["end"], **change)))
                # Perder os mesmos 216 bytes em outra posição continua sendo falha.
                with self.assertRaises(ValueError):
                    stable([data["end"]] * 3 + [dict(data["end"], free=104008)])

    def test_distinct_crossings(self):
        pairs = set()
        for keys, start, end in FINAL_CASES.values():
            self.assertIn(keys, ("LO", "OL", "NS", "SN"))
            pair = frozenset((tuple(start[:2]), tuple(end[:2])))
            self.assertEqual(len(pair), 2)
            self.assertNotIn(pair, pairs)
            pairs.add(pair)
        self.assertEqual(len(pairs), 20)

    def test_arrival_event(self):
        s = Mock()
        s.position.return_value = [37, 15, 12, 39]
        s.g.unlocked.side_effect = [False, False, True]
        first_arrival(s, s.position())
        s.verify.assert_called_once_with([37, 15, 11, 39])
        s.move.assert_called_once_with("L")
        s.g.unlocked.side_effect = [True]
        with self.assertRaisesRegex(ValueError, "Chamada"):
            first_arrival(s, s.position())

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
