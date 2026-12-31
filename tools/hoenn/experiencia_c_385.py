"""Cenários de subida por EXP. Os golpes já fazem parte da equipe criada pela ROM."""
from typing import NamedTuple


class Case(NamedTuple):
    source: int
    level: int
    target: int
    move: int
    held: int = 0
    trainer: bool = False
    cancel: bool = False
    gap: int | None = 1
    ball: bool = True


TRAINER = 1884
TRAINER_FLAG = 0x1060 + TRAINER - 1807
GRASS = (0, 16, 2, 3)
SEA = (92, 12, 22, 15)
EVERSTONE = 245
METAL_COAT = 441
LUCKY_EGG = 470

# gap é a EXP que falta para subir. None conserva a EXP de criação.
CASES = {
    "bulbasaur": Case(1, 15, 2, 75),
    "charmander": Case(4, 15, 5, 225),
    "squirtle": Case(7, 15, 8, 352),
    "chikorita": Case(152, 15, 153, 75),
    "cyndaquil": Case(155, 13, 156, 52),
    "totodile": Case(158, 17, 159, 44),
    "treecko": Case(252, 15, 253, 72),
    "torchic": Case(255, 15, 256, 488),
    "mudkip": Case(258, 15, 259, 88),
    "turtwig": Case(387, 17, 388, 75),
    "chimchar": Case(390, 13, 391, 52),
    "piplup": Case(393, 15, 394, 64),
    "cyndaquil-nivel-inteiro": Case(155, 13, 156, 52, held=LUCKY_EGG, gap=None),
    "onix": Case(95, 29, 208, 157, held=METAL_COAT),
    "onix-sem-item": Case(95, 29, 95, 157),
    "nincada": Case(290, 19, 291, 10),
    "nincada-sem-bola": Case(290, 19, 291, 10, ball=False),
    "kadabra": Case(64, 35, 65, 94, trainer=True),
    "kadabra-segundo": Case(64, 35, 65, 94, trainer=True, gap=600),
    "kadabra-everstone": Case(64, 35, 65, 94, held=EVERSTONE, trainer=True),
    "kadabra-cancelado": Case(64, 35, 64, 94, trainer=True, cancel=True),
    "kadabra-abaixo": Case(64, 34, 64, 473),
    "kadabra-sem-subida": Case(64, 35, 64, 94, trainer=True, gap=None),
    "haunter": Case(93, 35, 94, 506, trainer=True),
    "haunter-everstone": Case(93, 35, 93, 506, held=EVERSTONE, trainer=True),
}
