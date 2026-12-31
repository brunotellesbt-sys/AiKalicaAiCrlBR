"""Casos adicionais do #385. IDs das espécies e itens em Gen 1–4."""
from typing import NamedTuple

from condicoes_385 import Case


class Site(NamedTuple):
    start: tuple[int, int, int, int]
    direction: int = 0
    arrival: tuple[int, int, int, int] | None = None

    @property
    def position(self):
        return self.arrival or self.start


# Os dois lados de cada passagem usam a mesma posição de partida.
WOODS = Site((0, 19, 10, 39), 64, (24, 11, 16, 38))
ICE = Site((24, 49, 27, 11), 16, (24, 83, 17, 10))
ENTRANCE = Site((0, 25, 35, 25), 64, (24, 52, 4, 6))
INTERIOR = Site((24, 53, 32, 32))

# Dawn Stone (220) já tem os dois pares por sexo no #394.
STONES = {
    211: {"vulpix": (37, 38), "growlithe": (58, 59), "flareon": (133, 136)},
    212: {"poliwhirl": (61, 62), "shellder": (90, 91), "staryu": (120, 121),
          "vaporeon": (133, 134), "lombre": (271, 272)},
    213: {"pikachu": (25, 26), "magneton": (82, 462), "jolteon": (133, 135), "nosepass": (299, 476)},
    214: {"vileplume": (44, 45), "weepinbell": (70, 71), "exeggcute": (102, 103),
          "leafeon": (133, 470), "nuzleaf": (274, 275)},
    215: {"glaceon": (133, 471)},
    216: {"bellossom": (44, 182), "sunkern": (191, 192)},
    217: {"nidorina": (30, 31), "nidorino": (33, 34), "clefairy": (35, 36),
          "jigglypuff": (39, 40), "skitty": (300, 301)},
    218: {"togetic": (176, 468), "roselia": (315, 407)},
    219: {"murkrow": (198, 430), "misdreavus": (200, 429)},
}

CASES = {}
for item, pairs in STONES.items():
    for name, (source, target) in pairs.items():
        # Conferir as cinco pedras de Eevee mesmo acima do limite de amizade.
        friendship = 200 if source == 133 else None
        CASES[name] = (Case(source, target, stone=item, friendship=friendship), None)
    # A pedra incompatível deve permanecer na mochila.
    incompatible = 25 if item == 211 else 37
    CASES[f"incompativel-{item}"] = (Case(incompatible, incompatible, stone=item), None)

for name, source, target in (("magneton", 82, 462), ("nosepass", 299, 476)):
    CASES[name + "-rota110"] = (Case(source, source), Site(ENTRANCE.start))
    CASES[name + "-entrada"] = (Case(source, target), ENTRANCE)
    CASES[name + "-interior"] = (Case(source, target), INTERIOR)

for name, site in (("bosque", WOODS), ("gelo", ICE)):
    CASES[name + "-fora"] = (Case(133, 133, friendship=100), Site(site.start))
    CASES[name] = (Case(133, 133, friendship=100), site)
    for hour, label, evolution in ((12, "dia", 196), (23, "noite", 197)):
        # Nesta equipe o Rare Candy soma quatro pontos de amizade.
        CASES[f"{name}-{label}-159"] = (Case(133, 133, friendship=155, hour=hour), site)
        CASES[f"{name}-{label}-160"] = (Case(133, evolution, friendship=156, hour=hour), site)

# O local não substitui a pedra nem interfere no horário. Testar também
# um golpe de Fada (Charm) no recorte exclusivo das gerações 1 a 4.
CASES.update({
    "bosque-charm": (Case(133, 196, friendship=156, hour=12, move=204), WOODS),
    "gelo-charm": (Case(133, 197, friendship=156, hour=23, move=204), ICE),
    "feebas-beleza": (Case(349, 349, level=29, beauty=170), None),
    "feebas-sem-escama": (Case(349, 349, level=29), None),
    "feebas-abaixo": (Case(349, 349, level=28, held=234), None),
    "feebas-escama": (Case(349, 350, level=29, held=234, beauty=0), None),
    "feebas-acima": (Case(349, 350, level=30, held=234), None),
    "feebas-outro-item": (Case(349, 349, level=29, held=218), None),
    "feebas-shiny-stone": (Case(349, 349, stone=218), None),
    "eevee-shiny-stone": (Case(133, 133, stone=218), None),
})
