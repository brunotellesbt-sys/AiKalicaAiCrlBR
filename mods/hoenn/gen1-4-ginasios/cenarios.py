"""Peças de 16 px desenhadas nos bancos locais. Cada índice usa uma cor de 15 bits."""

from functools import lru_cache
from random import Random
from PIL import Image, ImageDraw
from percursos import SPECS, geometry, leader

# Sombra, quatro tons do ambiente, cinco de relevo e cinco de destaque.
COLORS = [
    "150f2b 211938 302447 392955 493664 645385 403c61 655880 8c80a7 bab1cf e2daf2 76339f aa5dde ce93ff 8aecfa ffeebf",
    "18464c 216050 33835e 43a464 6dc76b a5e483 997055 c9976c e8be8c fbdca0 fff3c6 af486d e8688a ff9bb3 ffd3de fffdf4",
    "101d33 152841 213657 2b4667 415b77 557692 344966 5d7795 8ca3bb b3c9da e1edf1 095e97 169ccc 50e1f7 f7ae44 fff5a5",
    "172e32 1d402e 255736 36753a 599842 94bb4d 684234 976035 c7894b eab866 ffdf90 b63737 e3562e ff8a34 ffe351 fff4bc",
    "122d62 123e79 18558f 2066a4 2188bb 40b4d3 4b89c0 77b7e3 9dd9f5 c6edff e5faff 415fca 829af1 6ee8fd affff9 ffffff",
    "0c2330 123847 155263 176570 228080 3eaba1 353b56 586079 828c9f a5b9bc d5e1cc 802b4a b53b4b ed5f46 fab555 fff5ab",
    "160f2e 21183e 2e2053 3b2766 5c3785 8350b8 483c75 755994 9775b9 bba1de e3d0ff a7587b da8476 f4ae78 ffde8b fffcdc",
    "223543 2b404e 435b6d 536f7f 668192 8399a3 607a8e 97aeb4 bacece d3e1da f3f5df 217d7d 41b4ad 82e0cc f5a64f fffab0",
]


def palette(i):
    return [int(c, 16) for c in COLORS[i].split()]


def diamond(d, x, y, r, c):
    d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=c)


def plus(d, x, y, c):
    d.line((x - 1, y, x + 1, y), c)
    d.line((x, y - 2, x, y + 2), c)


def bloom(d, x, y, c):
    for a, b in [(1, 1), (1, -1), (-1, -1), (-1, 1)]:
        d.rectangle((x + a * 2, y + b * 2, x + a * 2 + 1, y + b * 2 + 1), c)
    d.rectangle((x, y, x + 1, y + 1), 15)


@lru_cache(None)
def ground(i, v):
    im = Image.new("P", (16, 16), 2)
    d = ImageDraw.Draw(im)
    r = Random(v + 100 * i)
    if i in (1, 3):
        for _ in range(22):
            x, y = r.randrange(16), r.randrange(16)
            d.line((x, y, x + 1, y), r.choice([1, 3]))
        if v > 0:
            for x, y in [(3, 10), (11, 5)]:
                d.line((x - 2, y - 2, x, y, x + 2, y - 3), 4)
                d.point((x, y - 2), 5)
    elif i in (4, 5):
        for x, y in [(0, 5), (9, 12), (12, 2), (3, 9)]:
            d.line((x, y, x + 2, y, x + 3, y - 1, x + 5, y - 1), 3)
        if v:
            d.line((6, 7, 9, 7, 10, 6, 12, 6), 4 if v < 3 else 5)
    elif i == 6:
        for _ in range(6):
            d.point((r.randrange(16), r.randrange(16)), r.choice([3, 4]))
        if v > 1:
            d.point((11, 12), 9)
    elif i in (2, 7):
        d.line((0, 15, 0, 0, 15, 0), 1)
        d.line((1, 15, 1, 1, 15, 1), 3)
        for x in (3, 13):
            for y in (3, 13):
                d.point((x, y), 1)
        if v == 2:
            for y in range(4, 13, 2):
                d.line((4, y, 11, y), 1)
                d.line((4, y + 1, 11, y + 1), 3)
    else:
        for x in (-8, 0, 8, 16):
            for y in (0, 8, 16):
                diamond(d, x, y, 5, 1)
                diamond(d, x, y - 1, 4, 2)
        for _ in range(6):
            d.point((r.randrange(16), r.randrange(16)), 3)
    return im


def paving(i, axis):
    im = Image.new("P", (16, 16), 9)
    d = ImageDraw.Draw(im)
    if i in (1, 3):
        for y in (0, 8):
            d.line((0, y, 15, y), 7)
            d.line((0, y + 1, 15, y + 1), 10)
            d.line((4 + y, y, 4 + y, y + 7), 8)
            d.line((7 - y, 5 + y, 9 - y, 5 + y), 8)
    elif i in (2, 7):
        d.line((0, 15, 0, 0, 15, 0), 7)
        d.line((1, 15, 1, 1, 15, 1), 10)
        if i == 2:
            for x, y in [(3, 3), (12, 12)]:
                d.rectangle((x, y, x + 1, y + 1), 8)
    elif i == 4:
        im.paste(10, (0, 0, 16, 16))
        d.line((0, 9, 9, 0), 9)
        d.line((2, 11, 11, 2), 9, 2)
        d.line((10, 15, 15, 10), 9)
    elif i in (5, 6):
        d.rectangle((0, 0, 15, 15), 12 if i == 5 else 8)
        diamond(d, 7, 7, 5, 11 if i == 5 else 7)
        diamond(d, 7, 7, 3, 12 if i == 5 else 8)
    else:
        d.rectangle((0, 0, 15, 15), 7)
        for x, y in [(0, 0), (8, 0), (0, 8), (8, 8)]:
            d.rectangle((x, y, x + 6, y + 6), 8)
            d.line((x, y, x + 5, y), 9)
    if not axis:
        return im.point(
            [min(c, 8) if 9 <= c <= 10 else 7 if c >= 11 else c for c in range(256)]
        )
    return im


SIDES = [(0, -1), (1, 0), (0, 1), (-1, 0)]


@lru_cache(None)
def floor(i, links, axis):
    im = paving(i, axis)
    d = ImageDraw.Draw(im)
    for k in range(4):
        if not links & (1 << k):
            color = [10, 14, 13, 5, 15, 14, 14, 13][i]
            for a, b in [(0, 6), (1, color if axis else 8)]:
                p = [
                    (0, a, 15, a),
                    (15 - a, 0, 15 - a, 15),
                    (0, 15 - a, 15, 15 - a),
                    (a, 0, a, 15),
                ][k]
                d.line(p, b)
    return im


@lru_cache(None)
def verge(i, mask, diagonal):
    # A aba visual corre até a quina da próxima peça. A borda fica fora da faixa de movimento.
    im = ground(i, 0).copy()
    d = ImageDraw.Draw(im)
    for y in range(16):
        for x in range(16):
            ds = (y, 15 - x, 15 - y, x)
            near = min(
                [20]
                + [ds[k] for k in range(4) if mask >> k & 1]
                + [max(ds[k], ds[(k + 1) % 4]) for k in range(4) if diagonal >> k & 1]
            )
            if near > 12:
                continue
            # Degrau, rodapé e sombra em tons distintos para cada material.
            shades = [
                (7, 7, 7, 6, 6, 9, 8, 7, 6, 4, 3, 1, 1),
                (9, 8, 8, 7, 6, 4, 5, 5, 4, 4, 3, 1, 2),
                (8, 8, 8, 7, 6, 9, 7, 6, 3, 3, 4, 2, 1),
                (8, 8, 7, 7, 6, 5, 5, 4, 4, 3, 1, 2, 2),
                (10, 10, 9, 9, 8, 10, 9, 8, 7, 6, 4, 3, 5),
                (7, 7, 6, 6, 1, 14, 8, 7, 6, 3, 1, 3, 3),
                (8, 8, 7, 7, 6, 14, 8, 7, 6, 5, 4, 1, 1),
                (9, 9, 8, 8, 6, 10, 9, 7, 6, 3, 2, 1, 1),
            ]
            c = shades[i][near]
            pos = y if near in (15 - x, x) else x
            if pos in (0, 1, 14, 15) and 4 <= near <= 9 and i in (0, 2, 5, 6, 7):
                c = 6 if pos in (0, 15) else 9
            if i in (2, 7) and 5 <= pos <= 10 and near in (6, 7):
                c = 13
            if i in (1, 3) and near in range(5, 11):
                c = max(1, c - ((x * 3 + y * 7) % 5 < 2))
                if i == 1 and pos in (7, 8, 9) and near in (6, 7):
                    c = 14 if pos == 8 else 12
            if i == 4 and near >= 7 and (pos + near) % 8 in (1, 2):
                c = min(10, c + 1)
            d.point((x, y), c)
    return im


def needle(d, x, y, s):
    d.polygon(
        [
            (x - 2, y),
            (x - s, y - s * 2),
            (x + s // 2, y - 3 * s),
            (x + s, y - s),
            (x + 1, y),
        ],
        fill=1,
    )
    d.polygon(
        [
            (x, y - 1),
            (x - s + 1, y - s * 2),
            (x + s // 2, y - 3 * s + 2),
            (x + s - 2, y - s),
            (x + 1, y - 1),
        ],
        fill=6,
    )
    d.polygon(
        [(x, y - 2), (x - s + 1, y - s * 2), (x + s // 2, y - 3 * s + 2)], fill=13
    )
    d.line((x + s // 2, y - 3 * s + 2, x + s - 2, y - s, x + 1, y - 2), 9)
    d.line((x - s + 2, y - 2 * s, x + s // 2, y - 3 * s + 2), 15)


def tree(d, i):
    d.ellipse((0, 19, 31, 31), 1)
    d.rectangle((12, 18, 19, 29), 6)
    d.rectangle((14, 24, 16, 28), 8)
    d.line((9, 29, 12, 26, 16, 28, 21, 28), 7, 2)
    for x, y, r in (
        (16, 15, 12),
        (9, 16, 8),
        (22, 16, 8),
        (9, 10, 7),
        (21, 9, 8),
        (15, 7, 7),
    ):
        for dx, dy, t, c in (
            (0, 0, r, 1),
            (0, -1, r - 1, 3),
            (0, -2, r - 2, 4),
            (-1, -3, r - 3, 5),
        ):
            if i == 1 and c > 1:
                c += 9
            d.ellipse((x + dx - t, y + dy - t, x + dx + t, y + dy + t), c)
        d.line(
            (x - 3, y - 2, x - 2, y - 3, x, y - 3, x + 1, y - 5, x + 3, y - 5),
            15 if i == 1 else 4,
        )
    if i == 1:
        for x, y in [(6, 12), (20, 8), (18, 18)]:
            bloom(d, x, y, 14)
    else:
        for x, y in [(8, 15), (20, 8), (17, 19)]:
            d.line((x, y + 1, x + 2, y, x + 5, y), 5)


def lamp(d, i, x, y):
    d.ellipse((x - 5, y - 2, x + 5, y + 1), 1)
    d.rectangle((x - 3, y - 2, x + 3, y), 6)
    d.rectangle((x - 1, y - 7, x + 1, y - 3), 7)
    d.rectangle((x - 3, y - 12, x + 3, y - 6), 1)
    d.rectangle((x - 2, y - 11, x + 2, y - 7), 13)
    d.rectangle((x - 1, y - 10, x + 1, y - 8), 15)
    d.line((x - 3, y - 12, x + 3, y - 12), 9)
    d.line((x - 1, y - 13, x + 1, y - 13), 10)


def memorial(d):
    d.ellipse((1, 22, 30, 30), 1)
    d.rectangle((4, 22, 27, 27), 0)
    d.rectangle((5, 21, 26, 24), 7)
    d.line((6, 22, 25, 22), 9)
    d.rounded_rectangle((7, 4, 24, 22), 7, 6, 0)
    d.rounded_rectangle((8, 3, 23, 20), 7, 8, 9)
    d.rounded_rectangle((10, 6, 21, 19), 5, 6, 7)
    d.line((16, 8, 16, 15), 10, 2)
    d.line((13, 10, 19, 10), 10, 2)
    d.line((12, 17, 19, 17), 8)
    for x in (3, 27):
        d.rectangle((x - 1, 20, x + 1, 23), 9)
        d.ellipse((x - 2, 14, x + 2, 19), 12)
        d.line((x, 17, x, 19), 14)


def machine(d, lab):
    d.rounded_rectangle((1, 4, 30, 29), 3, 1)
    d.rectangle((2, 6, 29, 26), 6)
    d.rectangle((3, 7, 28, 23), 8)
    d.rectangle((3, 5, 28, 10), 10)
    d.rectangle((4, 11, 27, 16), 7)
    d.rectangle((5, 19, 26, 21), 1)
    for x in (5, 9, 13, 17):
        d.line((x, 20, x + 1, 20), 13)
    d.rectangle((4, 1, 21, 14), 6)
    d.rectangle((5, 2, 20, 13), 9)
    d.rectangle((6, 3, 19, 11), 0)
    d.rectangle((7, 4, 18, 10), 11)
    d.line((8, 8, 10, 8, 12, 5, 14, 9, 16, 7, 17, 7), 13)
    d.rectangle((23, 10, 27, 14), 2)
    d.line((24, 11, 26, 11), 14)
    d.line((24, 13, 26, 13), 12)
    if lab:
        for x in (6, 17):
            d.rectangle((x, 23, x + 7, 25), 8)
            d.line((x + 3, 24, x + 5, 24), 6)
    else:
        for x in (5, 10, 15, 20):
            d.line((x, 26, x + 2, 23), 14, 2)


def dragon(d):
    d.ellipse((2, 21, 29, 31), 1)
    d.rectangle((5, 21, 26, 27), 0)
    d.rectangle((6, 21, 25, 24), 7)
    d.line((6, 23, 25, 23), 14)
    d.polygon(
        [
            (3, 1),
            (14, 7),
            (25, 1),
            (26, 12),
            (29, 15),
            (22, 19),
            (24, 21),
            (8, 21),
            (9, 18),
            (4, 16),
            (6, 12),
        ],
        fill=6,
        outline=0,
    )
    d.polygon(
        [(5, 3), (13, 9), (24, 3), (22, 10), (16, 16), (9, 10)], fill=8, outline=9
    )
    d.polygon([(8, 8), (16, 11), (23, 8), (19, 15), (12, 15)], fill=2)
    d.line((9, 10, 13, 12), 14, 2)
    d.line((21, 10, 18, 12), 14, 2)
    d.rectangle((10, 14, 21, 18), 7)
    d.line((11, 14, 20, 14), 10)
    d.line((10, 18, 21, 18), 0)
    d.point((13, 16), 0)
    d.point((18, 16), 0)
    for x in (10, 20):
        d.line((x, 18, x, 20), 10, 2)
    diamond(d, 15, 6, 3, 14)
    diamond(d, 15, 6, 1, 15)


def crescent(d):
    d.ellipse((1, 24, 30, 31), 0)
    d.rectangle((6, 24, 25, 28), 6)
    d.rectangle((7, 24, 24, 25), 9)
    d.rectangle((11, 20, 20, 23), 7)
    d.ellipse((5, 2, 26, 22), 12)
    d.ellipse((6, 2, 25, 20), 14)
    d.ellipse((12, 0, 27, 16), 2)
    plus(d, 21, 9, 15)
    plus(d, 3, 6, 13)
    d.line((7, 10, 9, 6, 12, 4), 15)


def books(d):
    d.rectangle((1, 3, 30, 28), 1)
    d.rectangle((2, 1, 29, 26), 6)
    d.rectangle((3, 2, 28, 5), 10)
    for y in (7, 16):
        d.rectangle((3, y, 28, y + 7), 0)
        for x, c in zip(range(4, 28, 3), [8, 13, 12, 14, 9, 12, 10, 11]):
            d.rectangle((x, y + (x % 3), x + 1, y + 6), c)
            d.point((x, y + 4), 15)
        d.line((3, y + 7, 28, y + 7), 9)


@lru_cache(None)
def decor(i, kind):
    size = 32 if kind in ("main", "alt", "floe") else 16
    im = Image.new("P", (size, size))
    for x in range(0, size, 16):
        for y in range(0, size, 16):
            im.paste(ground(i, 0), (x, y))
    d = ImageDraw.Draw(im)
    if kind == "floe":
        # A face da placa termina na água, com espessura menor que a pista.
        shape = [
            (2, 10),
            (9, 5),
            (19, 4),
            (29, 10),
            (28, 19),
            (20, 23),
            (9, 21),
            (3, 18),
        ]
        d.polygon([(x, y + 4) for x, y in shape], fill=4, outline=1)
        d.polygon([(x, y + 2) for x, y in shape], fill=6)
        d.polygon(shape, fill=8, outline=9)
        d.line((6, 9, 10, 6, 19, 5, 24, 8), 10)
        d.line((10, 17, 14, 13, 19, 13, 22, 9), 7)
        plus(d, 8, 12, 15)
    elif kind == "light":
        lamp(d, i, 8, 14)
    elif kind == "small":
        if i == 0:
            d.ellipse((2, 11, 14, 14), 1)
            d.rounded_rectangle((4, 3, 12, 12), 3, 6, 1)
            # Pillow 11 deixa a coluna central vazia neste retângulo de largura ímpar.
            d.line((8, 5, 8, 11), 6)
            d.line((5, 6, 6, 4, 10, 4), 9)
            d.line((6, 8, 10, 8), 8)
        elif i in (1, 3):
            for x, y in [(4, 9), (11, 5), (11, 11)]:
                d.ellipse((x - 3, y - 2, x + 3, y + 3), 3)
                d.point((x - 2, y - 2), 5)
                bloom(d, x, y, 12 if x == 4 else 13)
        elif i in (2, 7):
            d.rectangle((1, 1, 14, 14), 1)
            d.rectangle((2, 2, 13, 12), 6)
            d.rectangle((3, 3, 12, 10), 8)
            d.rectangle((4, 4, 11, 9), 6)
            d.line((4, 4, 11, 9), 8, 2)
            d.line((11, 4, 4, 9), 8, 2)
            d.line((3, 2, 12, 2), 10)
        elif i == 4:
            d.polygon([(0, 8), (5, 3), (11, 3), (15, 8), (10, 13), (4, 13)], fill=6)
            d.polygon([(0, 8), (5, 3), (11, 3), (15, 8), (10, 11), (4, 11)], fill=9)
            d.line((3, 6, 6, 3, 11, 3), 15)
        elif i == 5:
            d.ellipse((1, 4, 14, 13), 1)
            d.ellipse((1, 3, 14, 11), 4)
            d.line((2, 7, 5, 4, 11, 4), 5)
            d.polygon([(7, 8), (10, 11), (6, 11)], fill=2)
            bloom(d, 9, 5, 13)
        else:
            diamond(d, 7, 7, 5, 4)
            diamond(d, 7, 7, 3, 5)
            plus(d, 7, 7, 14)
            d.point((13, 3), 10)
    elif kind == "accent":
        if i in (1, 3):
            d.ellipse((3, 10, 13, 14), 1)
            d.rectangle((6, 7, 10, 12), 9)
            d.ellipse((2, 2, 14, 9), 11)
            d.ellipse((3, 2, 13, 7), 12)
            d.rectangle((5, 4, 6, 5), 15)
            d.rectangle((9, 3, 10, 4), 15)
        elif i in (2, 7):
            d.rounded_rectangle((2, 1, 13, 14), 2, 6, 1)
            d.rectangle((4, 3, 11, 10), 1)
            for y in (4, 6, 8):
                d.line((5, y, 10, y), 5)
            d.line((6, 12, 10, 12), 13)
        else:
            plus(d, 6, 6, 5)
            d.point((9, 10), 9)
            d.point((6, 6), 10)
    elif i == 0:
        memorial(d)
    elif i in (1, 3):
        tree(d, i)
    elif i == 2 and kind == "main":
        machine(d, False)
    elif i in (2, 4):
        d.ellipse((1, 17, 30, 30), 1 if i == 2 else 6)
        d.ellipse((2, 16, 29, 27), 3 if i == 2 else 9)
        needle(d, 15, 24, 8)
        needle(d, 23, 24, 5)
        needle(d, 8, 26, 5)
        plus(d, 9, 8, 15)
    elif i == 5:
        dragon(d)
    elif i == 6:
        crescent(d)
    elif kind == "main":
        machine(d, True)
    else:
        books(d)
    return im


@lru_cache(None)
def rail(i, vertical):
    # Bancadas baixas nos lados das faixas de combate. O friso segue a linha de visão.
    im = ground(i, 0).copy()
    d = ImageDraw.Draw(im)
    if i in (1, 3):
        for x, y in [(2, 9), (9, 8), (15, 10)]:
            d.ellipse((x - 5, y - 5, x + 5, y + 5), 1)
            d.ellipse((x - 5, y - 6, x + 5, y + 3), 3)
            d.ellipse((x - 4, y - 6, x + 4, y), 4)
            d.line((x - 3, y - 3, x - 1, y - 5, x + 2, y - 5), 5)
        bloom(d, 6, 5, 12 if i == 1 else 14)
    elif i == 4:
        d.polygon(
            [(0, 4), (4, 2), (12, 4), (15, 2), (15, 10), (11, 14), (3, 12), (0, 14)],
            fill=6,
        )
        d.polygon(
            [(0, 4), (4, 2), (12, 4), (15, 2), (15, 7), (12, 10), (6, 8), (0, 10)],
            fill=9,
        )
        d.line((0, 4, 4, 2, 12, 4, 15, 2), 15)
        d.line((3, 11, 8, 6), 10)
    else:
        d.rectangle((0, 3, 15, 13), 1)
        d.rectangle((0, 4, 15, 10), 6)
        d.rectangle((0, 4, 15, 6), 8)
        d.line((0, 4, 15, 4), 9)
        d.line((0, 9, 15, 9), 4 if i == 0 else 12)
        d.rectangle((5, 2, 10, 11), 6)
        d.rectangle((6, 2, 9, 9), 7)
        d.rectangle((6, 2, 9, 4), 10)
        if i in (2, 7):
            d.line((6, 6, 9, 6), 13)
        if i in (5, 6):
            diamond(d, 7, 6, 2, 14)
    return im.transpose(Image.Transpose.ROTATE_90) if vertical else im


@lru_cache(None)
def crest(i):
    # Símbolo central atrás do líder, num pedestal com duas colunas.
    im = Image.new("P", (80, 32))
    for y in range(2):
        for x in range(5):
            im.paste(ground(i, 0), (x * 16, y * 16))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 4, 78, 31), 4, 1, 1)
    d.rectangle((3, 8, 76, 28), 6)
    d.rectangle((3, 9, 76, 23), 3)
    d.rectangle((3, 6, 76, 8), 8)
    d.line((3, 6, 76, 6), 10)
    for k in range(2):
        x = 4 + k * 61
        d.rectangle((x, 5, x + 10, 27), 7)
        d.rectangle((x + 2, 5, x + 4, 26), 9)
        d.rectangle((x - 1, 22, x + 11, 28), 6)
        d.rectangle((x - 1, 22, x + 11, 23), 9)
        d.rectangle((x - 1, 3, x + 11, 9), 6)
        d.rectangle((x, 3, x + 10, 5), 10)
        diamond(d, x + 5, 8, 3, 13)
        a = 20 + k * 40
        d.line((a, 11, a, 21), 4, 2)
        plus(d, a, 16, 14)
    d.ellipse((25, 0, 54, 29), 1)
    d.ellipse((26, 1, 53, 28), 7, 9)
    d.ellipse((28, 3, 51, 26), 2, 6)
    d.ellipse((30, 5, 49, 24), 11, 13)
    d.pieslice((31, 6, 48, 23), 0, 180, 10)
    d.rectangle((30, 13, 49, 16), 1)
    d.ellipse((35, 10, 44, 19), 1)
    d.ellipse((37, 12, 42, 17), 15)
    return im


@lru_cache(None)
def cluster(i, mode):
    im = ground(i, 1).copy()
    d = ImageDraw.Draw(im)
    if i in (1, 3):
        # Sombras de folhagem, com brotos e pequenas flores.
        for x, y in ((2, 4), (8, 6), (14, 2), (4, 13), (13, 12)):
            d.ellipse((x - 4, y - 3, x + 4, y + 3), 1)
            d.ellipse((x - 4, y - 4, x + 3, y + 1), 3)
            d.line((x - 3, y - 1, x - 1, y - 3, x + 1, y - 3), 4)
            d.point((x - 2, y - 2), 5)
        if mode:
            bloom(d, 5, 9, 13 if i == 1 else 14)
    elif i == 6:
        # Faixas de poeira estelar.
        for x, y in ((0, 9), (4, 6), (10, 3), (14, 10), (6, 14)):
            d.ellipse((x - 4, y - 3, x + 4, y + 3), 3)
            d.point((x, y), 4)
        if mode:
            plus(d, 4, 8, 10)
    elif i == 5:
        for x, y in ((2, 5), (10, 6), (5, 13)):
            d.ellipse((x - 3, y - 2, x + 4, y + 2), 1)
            d.ellipse((x - 3, y - 3, x + 4, y + 1), 4)
            d.line((x - 2, y - 2, x + 2, y - 2), 5)
        if mode:
            bloom(d, 10, 5, 12)
    elif i == 0:
        # As urnas repousam sobre lajes com inscrições.
        d.rectangle((1, 1, 14, 14), 1)
        d.rectangle((2, 1, 13, 12), 4)
        d.rectangle((3, 2, 12, 11), 3)
        if mode:
            diamond(d, 7, 7, 2, 7)
    else:
        d.rectangle((0, 4, 15, 12), 1)
        d.line((0, 4, 15, 4), 6)
        for x in range(0, 16, 4):
            d.line((x, 10, x + 3, 6), 7 if i == 2 else 5, 2)
        if mode:
            d.line((4, 13, 11, 13), 13)
    return im


def landscape(i, w, h, rnd, put, surface):
    # Os corredores industriais usam grupos alinhados. Uma orla irregular
    # delimita os canteiros e as placas de gelo, sem peças partidas.
    if i in (2, 7):
        for y in range(4, h - 4, 7):
            for x in range(1, w - 6, 10):
                for offset in range(5):
                    surface.setdefault((x + offset, y), cluster(i, offset == 2))
                put(x + 1, y + 1, "alt")
                put(x + 3, y + 1, "main")
    elif i == 4:
        for _ in range(60):
            x, y = rnd.randrange(1, w - 2), rnd.randrange(1, h - 2)
            if put(x, y, "floe"):
                put(x + 2, y + 1, "small")
    elif i == 0:
        for y in range(4, h - 3, 7):
            for x in range(2, w - 2, 8):
                for k in range(4):
                    put(x + k, y, "small")
                for k in range(4):
                    surface.setdefault((x + k, y + 1), cluster(i, k % 2))
    else:
        for z in range(w * h // 43):
            x, y = rnd.randrange(w), rnd.randrange(h)
            r = rnd.randrange(2, 5)
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    p = x + dx, y + dy
                    if not (0 <= p[0] < w and 0 <= p[1] < h):
                        continue
                    if 2 * dy * dy + dx * dx <= r * r + rnd.randrange(-2, 2):
                        surface.setdefault(p, cluster(i, rnd.randrange(5) == 0))


def terrain(i):
    _, w, h, _, eyes = SPECS[i]
    cells, road, actors = geometry(i)
    axis = set(road) | {leader(i)}
    rnd = Random(235 + i)
    surface = {}

    def zone(p):
        x, y = p
        mask = diag = 0
        for k, (dx, dy) in enumerate(SIDES):
            if (x + dx, y + dy) in cells:
                mask |= 1 << k
            if (x + dx - dy, y + dy + dx) in cells:
                diag |= 1 << k
        return mask, diag

    for y in range(h):
        for x in range(w):
            p = x, y
            mask, diag = zone(p)
            if p in cells:
                if p in axis:
                    mask = sum(
                        1 << k
                        for k, (dx, dy) in enumerate(SIDES)
                        if (x + dx, y + dy) in axis
                    )
                surface[p] = floor(i, mask, p in axis)
            elif mask or diag:
                surface[p] = verge(i, mask, diag)

    def put(x, y, kind, allow_edge=False):
        image = crest(i) if kind == "crest" else decor(i, kind)
        a, b = image.width // 16, image.height // 16
        pts = [(x + u, y + v) for u in range(a) for v in range(b)]
        if (
            x < 0
            or y < 0
            or x + a > w
            or y + b > h
            or any(p in (cells if allow_edge else surface) for p in pts)
        ):
            return False
        for u in range(a):
            for v in range(b):
                surface[x + u, y + v] = image.crop(
                    (16 * u, 16 * v, 16 * u + 16, 16 * v + 16)
                )
        return True

    c = w // 2
    lx, ly = leader(i)
    # Enquadrar os quatro postos, sem ramificar o piso principal.
    for x, y, f in eyes:
        vertical = f in (7, 8)
        for side in (-1, 1):
            for k in (-3, -2, 2, 3):
                p = (x + side, y + k) if vertical else (x + k, y + side)
                if p not in cells and 0 <= p[0] < w and 0 <= p[1] < h:
                    surface[p] = rail(i, vertical)
            u, v = (x + side * 2, y) if vertical else (x, y + side * 2)
            put(u, v, "light", True)
            for k in (-2, 2):
                u, v = (x + side * 2, y + k) if vertical else (x + k, y + side * 2)
                put(u, v, "small")
    # Saguão e plataforma do emblema. A entrada de Karen aponta para o sul.
    for x in range(c - 6, c + 7):
        if x not in (c, c + 1):
            surface[x, h - 1] = rail(i, False)
    for x in (c - 6, c + 4):
        put(x, h - 5, "main")
    for x in (c - 3, c + 3):
        put(x, h - 4, "light", True)
    for x in (c - 5, c - 4, c + 4, c + 5):
        put(x, h - 2, "small")
    put(c - 2, h - 2, "light", True)
    put(c + 2, h - 2, "light", True)
    ay = ly + 1 if i == 6 else ly - 2
    assert put(lx - 2, ay, "crest", True)
    for x in (lx - 6, lx + 5):
        put(x, ay, "main")
    for x in (lx - 3, lx + 3):
        put(x, ay + 1, "light")
    if i not in (2, 5):
        for x in (lx - 2, lx + 2):
            put(x, ly, "light", True)
    # Canteiros, fileiras de equipamentos e pares nas curvas.
    centers = []

    def group(u, v):
        if not (1 <= u < w - 2 and 1 <= v < h - 2) or any(
            abs(u - a) + abs(v - b) < 5 for a, b in centers
        ):
            return False
        if not put(u, v, "alt" if i in (2, 7) and len(centers) % 3 else "main"):
            return False
        centers.append((u, v))
        if i in (1, 3, 4, 5):
            for dx, dy in [(2, 1), (1, 2), (-1, 0)][: rnd.randint(1, 3)]:
                put(u + dx, v + dy, "small")
        elif i in (2, 7):
            put(u + 2, v, "main" if i == 2 else "alt")
        elif i == 0:
            for a in (-1, 2):
                put(u + a, v + 1, "small")
        return True

    for x, y in road[6:-3:4]:
        for dx, dy in rnd.sample(SIDES, 4):
            r = rnd.randint(3, 5)
            if group(x + dx * r - 1, y + dy * r - 1):
                break
    if i in (1, 3, 4):
        for _ in range(40):
            x, y = rnd.randrange(w), rnd.randrange(h)
            if group(x, y) and i in (1, 3):
                put(x - 2, y + 1, "main")
    landscape(i, w, h, rnd, put, surface)
    for y in range(h):
        for x in range(w):
            if (x, y) in surface:
                continue
            if i in (2, 7):
                if x % 6 == 0 and y % 5 == 0:
                    put(x, y, "accent")
            elif rnd.randrange(100) < (5 if i in (1, 3) else 4):
                put(x, y, "small" if rnd.randrange(3) == 0 else "accent")
            surface.setdefault((x, y), ground(i, rnd.choice((0, 0, 0, 1, 2, 3))))
    return surface
