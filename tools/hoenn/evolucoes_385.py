"""Casos de evolução da Gen 1–4. IDs nacionais e itens do jogo."""
from typing import NamedTuple


class Case(NamedTuple):
    source: int
    level: int
    target: int
    held: int = 0
    partners: tuple = ()
    ball: int = 1  # Poké Ball comum. 2 indica Great Ball.
    candies: int = 1
    shedinja: bool = False


# Começar dois níveis antes do mínimo. A primeira subida deve ser recusada.
CASES = {
    "nincada": Case(290, 18, 291, partners=(25, 46, 48, 23), candies=2, shedinja=True),
    "nincada-cheio": Case(290, 19, 291, partners=(25, 46, 48, 23, 41)),
    "nincada-great-ball": Case(290, 19, 291, ball=2),
    "nincada-everstone": Case(290, 19, 290, held=245),
    "mantyke": Case(458, 10, 226, partners=(25, 46, 48, 23, 223)),
    "mantyke-octillery": Case(458, 10, 458, partners=(224,)),
    "mantyke-sozinho": Case(458, 10, 458),
    "clamperl-item-errado": Case(366, 29, 366, held=441),
    "haunter-everstone": Case(93, 35, 93, held=245),
}
TRADES = {
    "kadabra": (64, 65),
    "machoke": (67, 68),
    "graveler": (75, 76),
    "haunter": (93, 94),
}
HELD = {
    "poliwhirl": (61, 186, 465),
    "slowpoke": (79, 199, 465),
    "onix": (95, 208, 441),
    "scyther": (123, 212, 441),
    "seadra": (117, 230, 227),
    "porygon": (137, 233, 228),
    "porygon2": (233, 474, 232),
    "clamperl-tooth": (366, 367, 399),
    "clamperl-scale": (366, 368, 398),
    "rhydon": (112, 464, 229),
    "electabuzz": (125, 466, 230),
    "magmar": (126, 467, 231),
    "dusclops": (356, 477, 233),
    "feebas": (349, 350, 234),
}
CASES.update({k: Case(s, 34, t, candies=2) for k, (s, t) in TRADES.items()})
CASES.update({k: Case(s, 28, t, held=h, candies=2) for k, (s, t, h) in HELD.items()})
# Os dois destinos de Clamperl compartilham o mesmo controle sem item.
for name, (source, _, _) in HELD.items():
    control = "clamperl" if source == 366 else name
    CASES[control + "-sem-item"] = Case(source, 29, source)
