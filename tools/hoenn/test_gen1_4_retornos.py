"""Caso 14 do #234. Separar percursos do mGBA e hipóteses de navegação."""

from pathlib import Path
from runpy import run_path
import sys
from struct import unpack_from
import unittest

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/retornos-258"
# O verificador também funciona como CLI e importa os leitores do próprio lote.
paths = sys.path.copy()
try:
    C = run_path(str(PROOF / "circuitos.py"))
finally:
    sys.path[:] = paths


class ReturnPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = rom_at_layer(ROOT, "Normal", "gen1-4-sem-bases")
        cls.flat = rom_at_layer(ROOT, "Normal", "gen1-4-sem-ledges")
        cls.pairs = C["targets"]("Normal")
        cls.routes = C["rows"]("desvios.tsv")

    def setUp(self):
        self.room = C["rooms"](self.rom)

    def test_current_rooms_after_ledge_removal(self):
        keys = set(self.pairs) | {(int(r["grupo"]), int(r["mapa"])) for r in self.routes}
        for edition in ("Normal", "Hard"):
            baseline = C["rooms"](rom_at_layer(ROOT, edition, "gen1-4-sem-ledges"))
            current = C["rooms"](rom_at_layer(ROOT, edition, "gen1-4-encontros"))
            for key in keys:
                self.assertEqual(vars(baseline(key)), vars(current(key)), (edition, key))

    def test_recorded_transitions_and_planned_detours(self):
        recorded = {
            ((24, 1), 68, 469): (11, 11),
            ((24, 1), 68, 488): (6, 6),
            ((24, 1), 488, 469): (6, 5),
            ((24, 7), 138, 272): (3, 6),
            ((24, 9), 43, 33): (3, 3),
        }
        plans = {
            ((0, 19), 1712, 1530): (66, []),
            ((37, 33), 377, 664): (10, ["Cut"]),
            ((24, 49), 68, 170): (160, []),
            ((26, 14), 532, 360): (236, ["Surf"]),
        }
        for edition in ("Normal", "Hard"):
            with self.subTest(edition=edition):
                self.assertEqual(C["verify"](edition), (recorded, plans))

    def test_unregistered_change_on_meteor_floor(self):
        changed = bytearray(self.flat)
        head = next(h for g, n, h in C["map_headers"](changed) if (g,n) == (24, 1))
        start = C["pointer"](changed, C["pointer"](changed, head) + 12)
        changed[start + 2 * 68 + 1] ^= 4
        with self.assertRaisesRegex(AssertionError, "Grade divergente"):
            C["level_paths"](changed, self.room, self.pairs)

    def test_no_inferred_return_or_coordinates_on_another_floor(self):
        a, b = (24, 1, 4, 14), (24, 1, 21, 22)
        areas = [{a[2:]}, {b[2:]}]
        trip = [a, a, b, (24, 2, 4, 14)]
        self.assertEqual(C["crossings"](trip, a[:2], areas), (1, 0))
        self.assertEqual(C["crossings"](trip + [a], a[:2], areas), (1, 1))

    def reject(self):
        with self.assertRaises(AssertionError):
            C["candidates"](self.room, self.pairs, self.routes)

    def test_wrong_woods_door_even_if_both_lead_to_route104(self):
        doors = self.room((24, 11)).warps
        a, b = doors[3], doors[4]
        doors[3] = (*a[:3], *b[3:])
        self.reject()

    def test_one_way_connection_to_route14(self):
        self.room((37, 32)).links.clear()
        self.reject()

    def test_tree_is_not_an_arbitrary_passable_object(self):
        objects = self.room((37, 32)).objects
        index = next(i for i, obj in enumerate(objects) if unpack_from("<HH", obj, 4) == (1, 47))
        # ID 130 tem o mesmo byte inferior de 386, mas identifica outro objeto.
        objects[index] = objects[index][:2] + b"\x00" + objects[index][3:]
        self.reject()

    def test_wrong_elevation_on_shoal_stairs(self):
        floor = self.room((24, 48))
        i = 12 * floor.w + 4
        cells = list(floor.cells)
        cells[i] = 0x4000 | (cells[i] & 0xFFF)
        floor.cells = tuple(cells)
        self.reject()

    def test_reversed_jump(self):
        east = self.room((26, 14))
        east.attrs[9 * east.w + 28] = 58
        self.reject()

    def test_blocked_surf_exit(self):
        west = self.room((26, 4))
        i = 58 * west.w + 39
        cells = list(west.cells)
        cells[i] |= 0x400
        west.cells = tuple(cells)
        self.reject()

    def test_incomplete_route(self):
        with self.assertRaises(AssertionError):
            C["candidates"](self.room, self.pairs, self.routes[:-1])


if __name__ == "__main__":
    unittest.main()
