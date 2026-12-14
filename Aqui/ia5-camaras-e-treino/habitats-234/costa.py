"""Passos desde o mapa vizinho. Só o primeiro ponto é preparado no emulador."""

from typing import NamedTuple

PALLET = 37 * 256
WATER = PALLET + 56
ROUTE = 30
KEYS = {"R": (16, 1, 0), "L": (32, -1, 0), "U": (64, 0, -1), "D": (128, 0, 1)}


class Lane(NamedTuple):
    # States are packed map, x, y, mode (1 on foot, 8 Surf).
    start: tuple
    entry: tuple
    cross: str
    approach: str
    search: str
    allowed: tuple


BAY = (92 * 256 + 69, 7, 4, 8)
WEST = (ROUTE, 0, 35, 8)
BEACH = (37 * 256 + 55, 71)
LANES = {
    "Pallet": Lane((PALLET + 39, 8, 0, 8), (PALLET, 8, 29, 8), "U", "UUUURRR", "RRRRRR", (279,)),
    "115-mar": Lane(BAY, WEST, "R", "RRRRRRDDDDDDD", "RRDLLU", (171,)),
    "115-terra": Lane(
        BAY, WEST, "R", "RRRRRRRRRUR" + "RRUURUUUUUUULULUUUUUU" + "RRUUUUUUUUUUUULLLLL", "LLLL", (417,)
    ),
    "Water-norte": Lane((*BEACH, 8, 1), (WATER, 0, 8, 1), "R", "RRRRDDRRRRRRRRRRRUUR", "R", (457,)),
    "Water-sul": Lane(
        (*BEACH, 12, 1), (WATER, 0, 12, 1), "R", "RRRDDRRRRDRRRRRRRRDDDDDDRRRUUR", "R", (457,)
    ),
    "Water-terra": Lane(
        (PALLET + 18, 23, 13, 1), (WATER, 0, 53, 1), "R", "RRRRRRRRRDDDRD", "DD", (206, 404, 405)
    ),
}


def reverse(steps):
    return steps[::-1].translate(str.maketrans("RLUD", "LRDU"))
