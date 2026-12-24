"""Verify the actual downloads. Do not accept a different sand tile of the same height."""

import json
from struct import unpack_from
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-curvas-praia"
sys.path.insert(0, str(PACK))
from curvas import EDITIONS, NE, NW, SAND, attribute, digest, install
from fachadas import caves, header, mountain, pointer, terrain
from gen1_4_downloads import CURRENT, rom_at_layer


def foam_grid(data, room, grid):
    # Os três cantos junto à grama conservam a espuma NO no quadrante
    # superior esquerdo. Conferir a arte e o comportamento antes de contar.
    result = grid.copy()
    layout = pointer(data, header(data, room))
    bank = pointer(data, layout + 20)
    for point, tile in grid.items():
        if tile not in (0x3358, 0x3335, 0x3280):
            continue
        index = (tile & 1023) - 640
        top = unpack_from("<H", data, pointer(data, bank + 12) + 16 * index)[0]
        if top == 0x4DAD:
            if data[pointer(data, bank + 16) + 4 * index] != 0x21:
                raise ValueError(("Broken sand behavior", room, point))
            result[point] = NW
    return result


def check_north(grid):
    # Work from the four cardinal neighbors and two northern diagonals,
    # independently of the routine which picked the replacement blocks.
    counts = {NW: 0, NE: 0}
    for (x, y), word in grid.items():
        if word >> 12 != 3 or word == 0x30A9:
            continue
        if any(
            grid[x + i, y + j] >> 12 == 1 for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))
        ):
            continue
        west = grid[x - 1, y - 1] >> 12 == 1
        east = grid[x + 1, y - 1] >> 12 == 1
        if west or east:
            expected = NW if west else NE
            if (west and east) or word != expected:
                raise ValueError(("Broken surf line", x, y, hex(word)))
            counts[expected] += 1
        elif word in (NW, NE):
            raise ValueError(("Unexpected surf corner", x, y))
    return counts


class NorthShore(unittest.TestCase):
    def test_downloads_and_reconstruction(self):
        records = json.loads((PACK / "manifest.json").read_bytes())
        for ed in EDITIONS:
            data = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            # As ilhotas ganharam grama e curvas no lugar da areia lisa.
            # Conferir cada mudança pela posição exata, sem liberar tiles
            # de grama ou contorno arbitrários ao redor das montanhas.
            original = rom_at_layer(ROOT, ed, "gen1-4-moradias")
            trimmed = rom_at_layer(ROOT, ed, "gen1-4-circuit-inicio")
            previous = bytearray(data)
            for n, room in caves().items():
                w, _, grid, start, _ = terrain(data, room)
                counts = check_north(foam_grid(data, room, grid))
                sand = terrain(original, room)[2]
                expected = terrain(trimmed, room)[2]
                # Include the other nine beaches, especially Moon-Dream (13).
                mountain_cells = mountain(grid)
                for x, y in mountain_cells:
                    for i in range(-2, 3):
                        for j in range(-2, 3):
                            if (x + i, y + j) not in mountain_cells:
                                point = x + i, y + j
                                self.assertEqual(grid[point], expected[point], (ed, room, point))
                                self.assertIn(
                                    sand[point],
                                    (
                                        0x310D,
                                        0x3114,
                                        0x3115,
                                        0x3116,
                                        0x3125,
                                        0x3126,
                                        0x312D,
                                        0x312E,
                                    ),
                                )
                if n not in (0, 1, 2, 3, 4, 5, 6, 7, 14):
                    continue
                self.assertEqual(counts, {NW: 3, NE: 3})
                for tile in (NW, NE, SAND):
                    self.assertEqual(attribute(data, room, tile), 0x21)
                for (x, y), word in grid.items():
                    if word in (NW, NE):
                        previous[start + 2 * (w * y + x)] = SAND & 255
            # If a later campaign adds another patch, the geometric checks
            # still run, while the historical BPS keeps its own parent.
            if ROOT / CURRENT == PACK / "manifest.json":
                self.assertEqual(digest(data), records[ed]["rom_sha256"])
                self.assertEqual(digest(previous), records[ed]["parent_sha256"])
                self.assertEqual(install(bytes(previous), ed), data)
                with self.assertRaises(ValueError):
                    install(data, ed)

    def test_west_and_east_flat_or_reversed(self):
        data = (ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba").read_bytes()
        for room in caves().values():
            grid = foam_grid(data, room, terrain(data, room)[2])
            for xy, tile in grid.items():
                if tile in (NW, NE):
                    for wrong in (SAND, NE if tile == NW else NW):
                        with self.assertRaisesRegex(ValueError, "Broken surf line"):
                            check_north({**grid, xy: wrong})


if __name__ == "__main__":
    unittest.main()
