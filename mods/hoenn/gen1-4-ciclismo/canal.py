"""Rota 97. Coordenadas de Celadon (0, 0), Rota 26 (32, 40), Rota 18 (-48, 190)."""

from pathlib import Path
from runpy import run_path

W, H = 76, 80
bank = run_path(
    str(Path(__file__).resolve().parent.parent / "gen1-4-porto-celadon/terreno.py")
)
SEA, REEF = bank["SEA"], bank["REEF"]
BLOCK = 0x152B
island, grove, quad = bank["island"], bank["grove"], bank["quad"]


def channel(g):
    # Abertura no recife ao sul da curva. A água exterior continua fechada.
    for y in range(66, 70):
        g[y][11:26] = [REEF] + [SEA] * 13 + [REEF]


def coast(g):
    # Quatro pares de árvores inteiros. Desembarque a oeste da placa e do alambrado.
    for y in range(5):
        g[y][50:58] = [0x112A] + [SEA] * 6 + [0x112C]
    g[5][50:58] = [0x3132] + [0x3133] * 6 + [0x3134]
    g[6][50:53] = [0x3008, 0x3009, 0x3008]
    g[6][54:58] = [0x3008, 0x3009, 0x3008, 0x3009]


def passage(g):
    # Faixas contíguas até nas diagonais, com mar comum além das pedras.
    bounds = [
        (0, 59, 73),
        (7, 54, 73),
        (14, 48, 70),
        (21, 45, 69),
        (30, 35, 62),
        (38, 30, 52),
        (46, 23, 49),
        (54, 15, 41),
        (62, 12, 33),
        (69, 14, 32),
        (74, 16, 27),
    ]
    for (y0, l0, r0), (y1, l1, r1) in zip(bounds, bounds[1:]):
        for y in range(y0, y1):
            left = l0 + round((l1 - l0) * (y - y0) / (y1 - y0))
            right = r0 + round((r1 - r0) * (y - y0) / (y1 - y0))
            g[y] = [BLOCK] * W
            g[y][left : right + 1] = [REEF] + [SEA] * (right - left - 1) + [REEF]
    for x, y in [
        (63, 5),
        (65, 6),
        (53, 12),
        (51, 14),
        (64, 23),
        (61, 25),
        (40, 29),
        (42, 30),
        (34, 37),
        (36, 38),
        (46, 43),
        (28, 48),
        (26, 50),
        (24, 51),
        (35, 54),
        (17, 58),
        (16, 60),
        (27, 65),
        (25, 66),
        (16, 68),
    ]:
        assert all(g[j][i] == SEA for i in (x, x + 1) for j in (y, y + 1)), (x, y)
        quad(g, x, y, bank["BOULDER"])
    for x, y in [(55, 12), (35, 41)]:
        island(
            g,
            x,
            y,
            [(2, 7), (1, 8), (0, 9), (0, 9), (0, 9), (0, 9), (1, 8), (2, 7), (3, 6)],
        )
        grove(g, x + 2, y + 2, 4)
    island(g, 19, 54, [(1, 5), (0, 6), (0, 8), (0, 9), (1, 9), (2, 9), (5, 8), (6, 8)])
    grove(g, 20, 55)
    quad(g, 26, 58, [0x31EB, 0x31EA, 0x31E9, 0x31E8])
    island(g, 45, 30, [(2, 4), (1, 5), (0, 6), (0, 6), (0, 6), (0, 6), (1, 5), (2, 4)])
    grove(g, 47, 32)
    # Somente o banco primário comum aparece na costura com a Rota 18.
    for y in range(74, 80):
        g[y] = [BLOCK] * W
        g[y][18:26] = [0x112A] + [SEA] * 6 + [0x112C]
        for x in range(0, 28, 2):
            if x not in range(18, 26):
                g[y][x : x + 2] = (
                    [0x40E, 0x40F]
                    if y == 74
                    else ([0x414, 0x415] if y % 2 else [0x41C, 0x41D])
                )
