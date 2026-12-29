"""Completar a vista da costa só onde a câmera já saiu dos mapas."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from itertools import groupby
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign, pointer

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-mata-dewford/manifest.json"
START, END = 0x46E8C0, 0x46F000
DIRECTORY = START + 0xA0
# Última linha da praia até o início do Repel.
EXTRA, LIMIT = 0x471A60, 0x472000
CALLS = ((0x15170A, 0x477C00, START), (0x151786, 0x51FE24, START + 8))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


# Faixas inclusivas (x inicial, x final, y inicial, y final, arte).
# Arte em ordem de leitura 2x2, ancorada na primeira célula da faixa.
# Em todo recorte, as primeiras faixas têm prioridade sobre o fundo.
TREES = (0x1D4, 0x1D5, 0x1DC, 0x1DD)
LEAVES = (0x14, 0x15, 0x1C, 0x1D)
BUSH = 0xC7
STONE = 0x71
OCEAN = 0x1D9
WATER = 0x170
REEF = 0x1F9
SCRUB = (0xC6, 0xC7, 0xC7, 0xC6)


def shifted(bands, dx, dy):
    """Mostrar a mesma margem do outro lado da conexão, mantendo a fase da arte."""
    return [(x + dx, x2 + dx, y + dy, y2 + dy, tile) for x, x2, y, y2, tile in bands
            if x2 + dx >= -7 and y2 + dy >= -7]


# Cada desenho está nas coordenadas do primeiro mapa. No vizinho, só o
# trecho exterior à grade pode receber uma cópia. A conexão real prevalece.
LAKE = [
    (-26, -26, 20, 20, 0xD8),
    (-25, -3, 20, 20, 0xD9),
    (-2, -2, 20, 20, 0xDA),
    (-1, -1, 20, 20, 0x01),
    (-26, -1, 21, 21, (0x1CE, 0x1CF)),
    (-26, -1, 22, 22, (0x1D6, 0x1D7)),
    (-26, -1, 23, 23, (0x1E6, 0x1E7)),
    (-26, -1, 24, 27, SCRUB),
    (0, 0, 20, 27, 0x70),
    (1, 5, 20, 27, STONE),
    (6, 6, 20, 27, 0x75),
    (7, 7, 20, 27, 0x190),
    (8, 19, 20, 20, REEF),
    (8, 19, 21, 27, WATER),
]
SHALLOWS = [
    (66, 66, -1, -1, 0x172),
    (67, 73, -1, -1, 0x17B),
    (74, 74, -1, -1, 0x174),
    (75, 79, -1, -1, REEF),
    (66, 79, -8, -2, WATER),
]
TANOBY = [
    (-8, -1, 68, 68, 0x7C),
    (-8, -1, 69, 69, 0x123),
    (-8, -1, 70, 79, OCEAN),
    (24, 31, 72, 72, 0x7C),
    (24, 31, 73, 73, 0x123),
    (24, 31, 74, 79, OCEAN),
]
KNOT = [
    (0, 0, -8, -1, 0x274),
    (1, 1, -8, -1, 0x73),
    (18, 19, -1, -1, (0x0E, 0x0F)),
    (2, 19, -8, -1, STONE),
    (20, 21, -8, -1, 0x75),
    (22, 23, -8, -1, OCEAN),
]
VERMILION = [
    (-12, -1, 37, 37, (0x24, 0x25)),
    (-12, -1, 38, 38, 0x123),
    (-12, -1, 39, 39, OCEAN),
    (-12, -1, 31, 36, LEAVES),
]
COAST14 = [
    (-8, -1, 60, 67, LEAVES),
    (0, 0, 60, 60, 0x124),
    (0, 0, 61, 67, 0x12A),
    (1, 18, 60, 60, 0x123),
    (1, 18, 61, 61, 0x243),
    (1, 18, 62, 67, OCEAN),
]
TOWER_SHORE = [
    (38, 38, 40, 43, 0x12C),
    (39, 40, 40, 42, 0x73),
    (42, 42, 40, 42, 0x73),
    (39, 47, 40, 42, STONE),
    (39, 47, 43, 43, 0x7C),
    (39, 47, 44, 44, 0x123),
    (72, 76, 40, 42, STONE),
    (77, 78, 40, 42, 0x75),
    (72, 78, 43, 43, 0x7C),
    (72, 78, 44, 44, 0x123),
    (79, 79, 40, 43, 0x12A),
    (38, 47, 44, 48, OCEAN),
    (72, 79, 44, 48, OCEAN),
]
# Os limites da Rota 118 também aparecem em Mauville e na Rota 123.
# A areia se afasta do campo de visão até dar lugar à vegetação da 123.
WEST118 = [
    (0, 5, -8, -1, SCRUB),
    (6, 6, -8, -1, 0x70),
    (7, 8, -8, -1, 0x73),
]
BEACH118 = [
    (56, 56, 20, 20, 0x12B),
    (57, 58, 20, 20, 0x12C),
    (59, 59, 20, 20, 0x145),
    (60, 60, 20, 20, 0x11A),
    (59, 59, 21, 21, 0x12B),
    (60, 62, 21, 21, 0x12C),
    (63, 63, 21, 21, 0x145),
    (64, 64, 21, 21, 0x11A),
    (63, 63, 22, 22, 0x12B),
    (64, 66, 22, 22, 0x12C),
    (67, 67, 22, 22, 0x145),
    (68, 68, 22, 22, 0x11A),
    (67, 67, 23, 23, 0x12B),
    (68, 69, 23, 23, 0x12C),
    (70, 70, 23, 23, 0x145),
    (71, 71, 23, 23, 0x11A),
    (70, 70, 24, 24, 0x12B),
    (71, 72, 24, 24, 0x12C),
    (73, 73, 24, 24, 0x145),
    (74, 74, 24, 24, 0x11A),
    (73, 73, 25, 25, 0x12B),
    (74, 87, 25, 25, 0x12C),
    (61, 87, 20, 20, SCRUB),
    (65, 87, 21, 21, SCRUB),
    (69, 87, 22, 22, SCRUB),
    (72, 87, 23, 23, SCRUB),
    (75, 87, 24, 24, SCRUB),
    (74, 87, 26, 27, WATER),
]
BANDS = {
    # Orla entre a água e a mata a oeste de Rustboro.
    (0, 3): [
        (-1, -1, 0, 32, 0x190),
        (-1, -1, 33, 33, 0x198),
    ],
    # Canais de Hoenn com fundo de árvores.
    (0, 18): [
        (26, 26, -8, -1, 0x190),
        (27, 36, -1, -1, 0x1F9),
        (27, 36, -8, -2, 0x170),
        (37, 37, -8, -1, 0x192),
        (38, 38, -8, -1, 0x73),
        (40, 41, -8, -1, 0x73),
        (49, 49, -8, -1, 0x73),
        (39, 78, -8, -1, STONE),
        (79, 79, -8, -1, 0x75),
        (26, 26, 22, 29, 0x190),
        (27, 42, 22, 22, 0x1F9),
        (27, 42, 23, 29, 0x170),
        (43, 43, 22, 29, 0x192),
        (44, 79, 22, 29, BUSH),
    ],
    (0, 35): shifted(LAKE, 40, 80),
    (0, 36): [
        *shifted(LAKE, 0, 0),
        (60, 79, 20, 20, REEF),
        (60, 79, 21, 27, WATER),
    ],
    (0, 37): [
        (-8, -1, 0, 0, REEF),
        (40, 47, 0, 0, REEF),
        (-5, -5, 34, 39, 0x190),
        (-4, -1, 39, 39, REEF),
        (-8, -6, 33, 33, 0x193),
        (-5, -5, 33, 33, 0x18A),
        (-8, -6, 34, 39, SCRUB),
        (40, 47, 46, 46, 0x193),
    ],
    (0, 38): [
        *shifted(BEACH118, -80, 0),
        (92, 94, -7, -7, 0x193),
        (95, 95, -7, -7, 0x18A),
        (95, 95, -6, -1, 0x190),
        (96, 99, -1, -1, 0x1F9),
        (96, 99, -8, -2, 0x170),
        (140, 147, -8, 5, 0x170),
        (140, 147, 6, 6, 0x193),
    ],
    # Lilycove. Continuar as duas laterais do terraço e fechar o telhado.
    (0, 5): [
        (-8, -1, 30, 30, REEF),
        (-8, -1, -8, 9, TREES),
        (0, 0, -8, -1, 0x70),
        (1, 1, -8, -1, 0x73),
        (2, 3, -8, -1, TREES),
        (4, 7, -7, -1, TREES),
        (8, 8, -8, -2, BUSH),
        (8, 8, -1, -1, 0x16),
        (9, 14, -1, -1, (0x1E4, 0x1E5)),
        (9, 14, -8, -2, TREES),
        (15, 18, -7, -1, TREES),
        (19, 22, -7, -1, TREES),
        (23, 23, -1, -1, 0x2F8),
        (24, 30, -1, -1, 0x2F9),
        (31, 31, -1, -1, 0x2FA),
        (23, 31, -8, -2, BUSH),
        (32, 33, -7, -1, TREES),
        (34, 35, -8, -1, TREES),
        (36, 38, -8, -1, 0x75),
        (39, 39, -8, -1, 0x190),
        *SHALLOWS,
    ],
    (0, 39): shifted(SHALLOWS, -80, 10),
    # Ever Grande. A encosta desce até a orla, deixando o mar aberto.
    (0, 8): [
        (-1, -1, -8, 50, 0x17A),
        (0, 6, -8, -1, 0x73),
        (30, 30, -8, -1, 0x75),
        (32, 37, -8, -1, 0x75),
        (38, 38, -1, -1, 0x72),
        (38, 38, -8, -2, 0x75),
        (39, 39, -8, -1, 0x75),
        (7, 39, -8, -1, STONE),
        (40, 40, -8, 53, 0x17C),
    ],
    # Oeste da Rota 110 e de Slateport, junto à quina da orla.
    (0, 25): [
        (-1, -1, -8, 4, 0x192), (-1, -1, 5, 5, 0x19A),
        (-1, -1, 52, 59, 0x75), (-8, -2, 52, 59, STONE),
    ],
    (0, 1): [(-1, -1, -8, 3, 0x192), (-1, -1, 4, 4, 0x19A)],
    # Rota 104. A conexão com Sea393 começa em y=27.
    (0, 19): [
        (-8, -1, 25, 25, (0x1E4, 0x1E5)),
        (-8, -1, 26, 26, 0x189),
        (-8, -1, -8, 24, TREES),
    ],
    (93, 93): [
        (23, 23, -7, -2, 0x192),
        (23, 23, -1, -1, 0x19A),
        (24, 31, -1, -1, 0x189),
        (24, 31, -2, -2, (0x1E4, 0x1E5)),
        (24, 31, -7, -3, TREES),
    ],
    # Rota 118. O canal entre as praias tem três células de água.
    (0, 33): [
        *WEST118,
        (80, 87, -8, -1, SCRUB),
        (9, 10, -8, -1, STONE),
        (11, 12, -8, -1, 0x75),
        (13, 13, -8, -1, 0x72),
        (14, 19, -8, -1, SCRUB),
        (20, 20, -2, -1, 0x120),
        (21, 21, -2, -1, 0x124),
        (22, 22, -2, -1, 0x125),
        (20, 20, -3, -3, 0x118),
        (21, 21, -3, -3, 0x119),
        (22, 22, -3, -3, 0x11D),
        (20, 22, -8, -4, SCRUB),
        (26, 26, -1, -1, 0x123),
        (27, 28, -1, -1, 0x124),
        (29, 29, -1, -1, 0x122),
        (26, 26, -2, -2, 0x11B),
        (27, 28, -2, -2, 0x119),
        (29, 29, -2, -2, 0x11A),
        (26, 29, -8, -3, SCRUB),
        (39, 39, -1, -1, 0x16),
        (30, 39, -8, -1, SCRUB),
        *BEACH118,
    ],
    (0, 2): shifted(WEST118, 40, 0),
    # Cristas das Rotas 131 e 132, dos dois lados de Pacifidlog.
    (0, 46): [
        (-8, 20, -8, -1, STONE),
        (21, 21, -8, -1, 0x190),
        (25, 25, -8, -1, 0x192),
        (27, 27, -8, -1, 0x73),
        (30, 31, -8, -1, 0x73),
        (33, 41, -1, -1, 0xA9),
        (42, 43, -8, -1, 0x75),
        (45, 45, -8, -1, 0x75),
        (26, 45, -8, -1, STONE),
        (46, 46, -8, -1, 0x190),
    ],
    (0, 47): [(68, 68, -8, -1, 0x17A), (69, 70, -8, -1, 0x73), (71, 87, -8, -1, STONE)],
    # Sky Pillar. Continuar a torre e fechar a areia sob a entrada.
    (24, 78): [
        (12, 12, -8, -1, 0x2A0),
        (13, 13, -8, -1, (0x2A1, 0x2A1, 0x2A2, 0x2A2)),
        (14, 14, -8, -1, 0x2A2),
        (15, 15, -8, -1, (0x2A3, 0x2A3, 0x2A2, 0x2A2)),
        (16, 16, -8, -1, 0x2A4),
        (12, 12, 23, 23, 0x19A),
        (13, 17, 23, 23, 0x12C),
        (18, 18, 23, 23, 0x198),
    ],
    (26, 9): [
        (0, 0, -8, -1, STONE),
        (1, 2, -8, -1, 0x73),
        (3, 27, -8, -1, BUSH),
        (28, 31, -8, -1, 0x75),
        (32, 32, -8, -1, 0x190),
    ],
    # Entre Cerulean e as rotas 24 e 25, acompanhar a margem da outra câmera.
    (37, 3): [
        (36, 55, -8, -1, 0x1D9),
        (48, 55, 0, 2, 0x1D9),
        (48, 55, 3, 3, (0x10A, 0x10B)),
        (48, 55, 4, 4, (0xFA, 0xFB)),
        (48, 55, 5, 9, LEAVES),
    ],
    (37, 24): VERMILION,
    (37, 5): shifted(VERMILION, 12, -40),
    (37, 43): [
        (24, 31, 25, 26, 0x7C),
        (24, 31, 27, 27, 0x123),
        (24, 31, 28, 39, 0x1D9),
    ],
    # Entrada do cânion e ligação com o mar ao sul.
    (37, 60): [*TANOBY, (-8, -1, 80, 87, OCEAN), (24, 31, 80, 87, OCEAN)],
    (37, 61): shifted(TANOBY, 48, -80),
    (37, 12): KNOT,
    (37, 45): shifted(KNOT, -24, 120),
    # Kin Isle e o porto. Alinhar as copas com a Bond Bridge.
    (37, 14): [
        (-8, 31, -7, -1, LEAVES),
        (-8, -1, 19, 38, LEAVES),
        (-8, -1, 40, 40, 0x69),
        (-8, -1, 41, 41, 0x6C),
        (-8, -1, 42, 44, STONE),
        (-8, -1, 45, 45, 0x7C),
        (-8, -1, 46, 46, STONE),
        (-8, -1, 47, 47, 0x7C),
        (-8, -1, 39, 39, (0x24, 0x25)),
        (24, 31, -1, 22, LEAVES),
        (24, 31, 23, 23, (0x24, 0x25)),
        (24, 31, 24, 24, 0x69),
        (24, 31, 25, 25, 0x6C),
        (24, 31, 26, 39, STONE),
    ],
    (37, 49): [
        (-8, -1, -7, -2, LEAVES),
        (-8, -1, -1, -1, (0x24, 0x25)),
        (-8, -1, 0, 0, 0x69),
        (-8, -1, 1, 1, 0x6C),
        (-8, -1, 2, 4, STONE),
        (-8, -1, 5, 5, 0x7C),
        (-8, -1, 6, 6, STONE),
        (-8, -1, 7, 8, 0x7C),
        (24, 39, -8, -1, STONE),
        (40, 42, -8, -1, 0x75),
        (43, 43, -8, -1, 0x24E),
    ],
    # Bond Bridge. Seguir os troncos e as paredes nos dois lados da água.
    (37, 48): [
        (0, 25, -8, -1, LEAVES),
        (26, 26, -8, -1, 0x72),
        (27, 27, -8, -1, 0x202),
        (45, 45, -8, -1, 0x204),
        (46, 46, -8, -1, 0xA0),
        (47, 56, -7, -1, LEAVES),
        (63, 63, 20, 27, 0x204),
        (64, 64, 20, 27, 0xA0),
        (65, 84, 20, 27, LEAVES),
        (85, 85, 20, 27, 0x72),
        (86, 95, 20, 27, (0x1C, 0x1D, 0x14, 0x15)),
        (96, 101, 20, 20, 0x01),
        (96, 101, 21, 21, (0x0E, 0x0F)),
        (96, 101, 22, 27, (0x1C, 0x1D, 0x14, 0x15)),
    ],
    # Ao lado da Trainer Tower, deixar a conexão central com Quest Isle livre.
    (37, 58): [
        (47, 47, -8, -1, 0x12C),
        (48, 48, -8, -1, 0x73),
        (50, 50, -8, -1, 0x75),
        (53, 54, -1, -1, 0x7C),
        (55, 55, -8, -1, (0x2A0, 0x2A0, 0x2A8, 0x2A8)),
        (56, 57, -8, -1, (0x2B1, 0x2B2, 0x2A9, 0x2AA)),
        (58, 59, -8, -1, (0x2B3, 0x2B4, 0x2AB, 0x2AC)),
        (60, 60, -8, -1, (0x2B5, 0x2B5, 0x2AD, 0x2AD)),
        (61, 61, -8, -1, (0x2A6, 0x2A6, 0x2AE, 0x2AE)),
        (62, 63, -1, -1, 0x7C),
        (66, 66, -8, -1, 0x73),
        (68, 68, -8, -1, 0x75),
        (69, 69, -8, -1, 0x12A),
        (49, 67, -8, -1, STONE),
        *TOWER_SHORE,
    ],
    (37, 17): shifted(TOWER_SHORE, -48, -40),
    (37, 32): COAST14,
    (37, 33): shifted(COAST14, 72, -40),
    # Vista da mata da Rota 14 a partir da faixa de mar a oeste de Coast26.
    (90, 80): [
        (-9, 2, -4, -4, 0x01),
        (-9, 2, -3, -3, (0x0E, 0x0F)),
        (-9, 2, -2, -2, (0x1E, 0x1F)),
        (-9, 2, -1, -1, (0x24, 0x25)),
        (3, 3, -8, -1, 0x12A),
        (-8, -1, 0, 0, 0x123),
        (-8, 1, -5, -5, 0xE7),
        (2, 2, -5, -5, 0xF7),
        (4, 9, -8, -1, OCEAN),
        (-8, -1, 1, 1, 0x243),
        (-8, -1, 2, 8, OCEAN),
    ],
    (37, 34): [(1, 1, -8, -1, 0x12C), (2, 47, -7, -1, LEAVES)],
    (37, 36): [(53, 53, 20, 27, 0x12C), (54, 67, 20, 27, (0x1C, 0x1D, 0x14, 0x15))],
    # Litoral de Kanto e enseada de Fuchsia.
    (76, 21): [(-1, -1, -8, -1, 0x12C), (0, 57, -8, -1, LEAVES), (58, 58, -8, -1, 0x12A)],
    (76, 27): [
        (-8, 5, -1, -1, (0x24, 0x25)),
        (-8, 5, -7, -2, LEAVES),
        (6, 35, -8, -1, LEAVES),
        (36, 36, -8, 0, 0x12A),
    ],
}


def edits():
    return {
        (93, 93): [(31, y, 0x1170, 0x1192) for y in range(11)]
        + [(31, 11, 0x1170, 0x119A)],
        (37, 32): [
            (x, y, old + x % 2 if x != 21 or y < 58 else tip, new + x % 2 if y != 56 else new)
            for y, old, tip, new in (
                (56, 0x300E, 0, 0x3001),
                (57, 0x041E, 0, 0x040E),
                (58, 0x0414, 0x0417, 0x041E),
                (59, 0x041C, 0x041F, 0x0424),
            )
            for x in range(22)
        ],
        # O recife termina na primeira célula de Lilycove, encostado à parede.
        (0, 5): [(0, 30, 0x1170, 0x15F9), (1, 30, 0x1192, 0x1592)],
        # A água entre a Rota 122 e Lilycove estava na altura de terra.
        # Manter a altura 1 até o fim do canal, inclusive na troca de mapa.
        (0, 36): [
            (x, y, 0x3170, 0x1170)
            for y in range(15, 20)
            for x in range(76 if y < 17 else 67, 80)
        ],
        # O antigo filete de terra de Kanto ficava entre duas áreas de mar.
        # Conservar o limite dos troncos e limpar os dois lados da margem.
        (90, 98): [
            (x, 9, 0x3001, 0x112B) for x in range(27, 33)
        ] + [
            (x, 9, 0x0424 + (x - 33) % 2, 0x1643) for x in range(33, 63)
        ] + [
            (x, 10, 0x1120 if x == 27 else 0x1123, 0x112B) for x in range(27, 63)
        ] + [
            (27, y, 0x1129, 0x112B) for y in range(11, 19)
        ],
    }


def corner(game, key):
    # Além do fim de uma conexão, a câmera ainda vê a quina do outro
    # mapa. Copiar a área real de 111, 119 ou Lilycove com o banco certo.
    corners = {
        # destino: (mapa de origem, x, y, x no destino, y no destino, lado)
        (0, 33): ((0, 26), 33, 133, -7, -7, 7),
        (0, 38): ((0, 34), 33, 133, -7, -7, 7),
        (0, 36): ((0, 5), 0, 30, 80, 20, 8),
    }
    if key not in corners:
        return
    source, sx, sy, dx, dy, side = corners[key]
    layout = game.layouts[game.lids[source]]
    width, height = unpack_from("<II", game.data, layout)
    grid = pointer(game.data, layout + 12)

    def bank(k, tile):
        lid = game.lids[k]
        offset = 16 if tile < game.limits[lid][0] else 20
        return pointer(game.data, game.layouts[lid] + offset)

    if sx + side > width or sy + side > height:
        raise ValueError(f"Quina fora da origem {source}")
    strips = []
    # A quina copiada precisa refletir a grade já editada pelo Porymap.
    updated = {(x, y): new for x, y, old, new in edits().get(source, [])}
    for i in range(side):
        pos = grid + 2 * ((sy + i) * width + sx)
        raw = unpack_from(f"<{side}H", game.data, pos)
        row = [updated.get((sx + j, sy + i), tile) for j, tile in enumerate(raw)]
        x, y = dx, dy + i
        for tile, cells in groupby(t & 0x3FF for t in row):
            if bank(key, tile) != bank(source, tile):
                raise ValueError(f"Bancos diferentes na diagonal de {key}")
            count = len(list(cells))
            end = x + count - 1
            for j, (left, right, top, bottom, art) in enumerate(strips):
                if (left, right, bottom, art) == (x, end, y - 1, tile):
                    strips[j] = (x, end, top, y, tile)
                    break
            else:
                strips.append((x, end, y, y, tile))
            x += count
    yield from strips


def table(game):
    # Diretório de layouts, seguido por faixas e blocos de arte compartilhados.
    index = bytearray()
    first = 8 * len(BANDS) + 4
    # Guardar a arte junto ao índice e só deslocar mapas inteiros para
    # a segunda reserva. Os dois deslocamentos partem de DIRECTORY.
    art = {}
    areas = bytearray()
    extra = bytearray()

    def pattern_bytes(x, y, pattern):
        start = ((x + 7) & 1) | (((y + 7) & 1) << 1)
        return pack("<4H", *(pattern[(i ^ start) % len(pattern)] for i in range(4)))

    for bands in BANDS.values():
        for x, _, y, _, pattern in bands:
            if not isinstance(pattern, int):
                art.setdefault(pattern_bytes(x, y, pattern), first + 8 * len(art))
    first += 8 * len(art)
    for key, bands in BANDS.items():
        bands = [*corner(game, key), *bands]
        layout = game.layouts[game.lids[key]]
        width, height = unpack_from("<II", game.data, layout)
        size = len(bands) * 6
        if DIRECTORY + first + len(areas) + size <= END:
            dest, offset = areas, first + len(areas)
        else:
            dest, offset = extra, EXTRA - DIRECTORY + len(extra)
        index += pack("<IHH", 0x08000000 + layout, offset, size)
        for x, end_x, y, end_y, pattern in bands:
            if end_x >= 0 and x < width and end_y >= 0 and y < height:
                raise ValueError(f"Faixa dentro de {key}: {x},{y}")
            if isinstance(pattern, int):
                # Bit 15 indica um único metatile, sem entrada na tabela de arte.
                offset = 0x8000 | pattern
            else:
                offset = art[pattern_bytes(x, y, pattern)]
            dest += pack("<4BH", max(0, x + 7), end_x + 7, max(0, y + 7), end_y + 7, offset)
    if first + len(areas) > END - DIRECTORY or len(extra) > LIMIT - EXTRA:
        raise ValueError("Tabela de câmera maior que a reserva")
    return index + bytes(4) + b"".join(art) + areas, extra


def background(game):
    data = bytearray(game.data)
    first, extra = table(game)
    if any(data[EXTRA:LIMIT]):
        raise ValueError("Área antes do Repel indisponível")
    data[EXTRA:EXTRA + len(extra)] = extra
    with TemporaryDirectory() as tmp:
        (Path(tmp) / "layouts.bin").write_bytes(first)
        subprocess.run(["arm-none-eabi-as", HERE / "fundo.s", "-o", "fundo.o"], cwd=tmp, check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text",
                        "fundo.o", "fundo.bin"], cwd=tmp, check=True)
        code = (Path(tmp) / "fundo.bin").read_bytes()
    if not 0 < len(code) <= END - START or any(data[START:END]):
        raise ValueError("Espaço entre Atlas Oeste e a abertura indisponível")
    for site, old, new in CALLS:
        if data[site:site + 4] != common["call"](old, site):
            raise ValueError(f"Consulta de fundo alterada em {site:#x}")
        data[site:site + 4] = common["call"](new, site)
    if code[DIRECTORY - START:] != first:
        raise ValueError("Endereço do diretório não coincide com fundo.s")
    data[START:START + len(code)] = code
    return bytes(data)


def build(base, out):
    import migrar

    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    previous = json.loads(BASE.read_bytes())
    for ed, data in raw.items():
        if sha256(data).hexdigest() != previous[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #359")
    with TemporaryDirectory() as tmp:
        before, folder, after = [Path(tmp) / n for n in ("base", "editor", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        game = Campaign(raw["Normal"])
        prepared = {ed: background(Campaign(data)) for ed, data in raw.items()}
        migrar.export(folder, prepared)
        paths = set()
        for key, rows in edits().items():
            lid = game.lids[key]
            for x, y, old, new in rows:
                if (old ^ new) & 0xFC00 and not (
                    (key == (0, 5) and (x, y, new) in ((0, 30, 0x15F9), (1, 30, 0x1592)))
                    or (key == (0, 36) and (old, new) == (0x3170, 0x1170))
                    or (key == (90, 98) and y == 9 and 27 <= x <= 62
                        and new == (0x112B if x < 33 else 0x1643))
                ):
                    raise ValueError(f"Altura ou colisão inesperada em J{lid} ({x}, {y})")
            common["edit"](folder, lid, game.names[key], rows)
            paths.add(f"data/layouts/J{lid}/map.bin")
        if set(migrar.differences(before, folder)) != paths:
            raise ValueError("Mudança fora dos cinco layouts")
        final = {ed: patch(data, folder, paths) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
