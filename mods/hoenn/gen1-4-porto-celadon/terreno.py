"""Plano de células para o Porymap. A origem do canal fica em (32,40) a partir de Celadon."""

W, H = 52, 70
SEA = 0x112B
REEF = 0x1643
BOULDER = (0x5CB, 0x5CC, 0x5D3, 0x5D4)
# x, y, direção fixa, alcance, treinador, gráfico
TRAINERS = (
    (11, 24, 10, 4, 173, 270),
    (21, 35, 9, 4, 462, 271),
    (15, 51, 10, 3, 1448, 270),
    (42, 61, 7, 4, 1446, 271),
)


def quad(g, x, y, words):
    assert 0 <= x < len(g[0]) - 1 and 0 <= y < len(g) - 1
    for j, v in enumerate(words):
        g[y + j // 2][x + j % 2] = v


def celadon(g):
    # Três copas inteiras e a cerca inferior. Manter os dois arbustos da foto.
    for y in range(33, 36):
        for x in range(43, 49):
            g[y][x] = 0x3008 + (x + y) % 2
    g[35][42], g[35][49] = 0x427, 0x426
    for y in range(37, 40):
        for x in range(42, 54):
            g[y][x] = 0x3008 + (x + y) % 2
    for y in range(32, 40):
        g[y][45:48] = [0x316D, 0x316E, 0x316F] if y > 32 else [0x3166] * 3
    g[32][44], g[32][48] = 0x3166, 0x3166
    for x, y in ((44, 34), (48, 34), (42, 38), (49, 38), (52, 38)):
        g[y][x] = 0x3004
    g[38][43] = g[38][50] = 0x405
    g[37][41] = 0x300F
    g[39][41] = 0x417
    g[37][54] = 0x416
    g[39][54] = 0x416


def vermilion(g):
    # Todas as peças de 2x2 saem inteiras antes de desenhar o limite de 1x1.
    for x, y in ((1, 9), (1, 11), (1, 13), (2, 15), (3, 17), (3, 23), (3, 25)):
        quad(g, x, y, [SEA] * 4)
    for y in range(38):
        g[y][0] = SEA if 16 <= y < 26 else REEF
        if 16 <= y < 26:
            g[y][1:3] = [SEA] * 2
    g[0][0:21] = [REEF] * 21
    for y in range(30, 38):
        g[y][47] = REEF
    # Retirar as duas metades embutidas no topo da casa sem alterar o telhado.
    assert g[3][8:10] == [0x6B6, 0x6B7]
    g[3][8:10] = [0x12A0, 0x12A1]
    g[37][37:39] = [SEA, SEA]
    g[38] = [REEF] + [SEA] * 46 + [REEF]
    g[39] = [REEF] * 48


# Kanto. O lado seco usa o conjunto de areia nativo, incluindo as oito
# combinações em que um degrau também encontra uma quina interna.
BEACH = {
    0: 0x115,
    1: 0x10D,
    2: 0x116,
    4: 0x11D,
    8: 0x114,
    3: 0x10E,
    6: 0x11E,
    9: 0x10C,
    12: 0x11C,
    16: 0x125,
    32: 0x126,
    64: 0x12D,
    128: 0x12E,
    8 + 128: 0x205,
    2 + 64: 0x206,
    8 + 32: 0x20D,
    2 + 16: 0x20E,
    1 + 128: 0x210,
    1 + 64: 0x211,
    4 + 32: 0x218,
    4 + 16: 0x219,
}


def island(g, x, y, lines):
    shape = {(x + i, y + j) for j, (l, r) in enumerate(lines) for i in range(l, r + 1)}
    for i, j in shape:
        assert g[j][i] == SEA, (i, j)
        mask = sum(
            1 << k
            for k, (u, v) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0)))
            if (i + u, j + v) not in shape
        )
        for k, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            if (
                (i + dx, j + dy) not in shape
                and (i + dx, j) in shape
                and (i, j + dy) in shape
            ):
                mask |= 16 << k
        assert mask in BEACH, (i, j, mask)
        g[j][i] = 0x3000 + BEACH[mask]


def channel():
    g = [[0x152B] * W for _ in range(H)]
    for y in range(14, 67):
        for x in range(7, 31 if y < 55 else W):
            g[y][x] = (
                REEF
                if (x == 7 or y == 66 or (x == 30 and y <= 55) or (y == 55 and x > 30))
                else SEA
            )
    # A largura da rua e as duas faces de cada tronco atravessam a divisa.
    for y in range(6):
        g[y] = [0x3008 + (x + y) % 2 for x in range(W)]
    for y in range(6, 14):
        g[y] = [0x3115] * W
    g[6] = [0x31D6] * W
    for x in (*range(0, 10, 2), *range(22, W, 2)):
        bottom = 11 if x < 8 or x >= 30 else 5
        for y in range(0, bottom, 2):
            g[y][x : x + 2] = [0x41C, 0x41D] if not y else [0x41E, 0x41F]
            r = x == 8 or (x == 6 and y >= 4)
            l = x == 22 or (x == 30 and y >= 4)
            if y + 1 == bottom:
                g[y + 1][x : x + 2] = [0x426 if l else 0x424, 0x427 if r else 0x425]
            else:
                g[y + 1][x : x + 2] = [0x416 if l else 0x414, 0x417 if r else 0x415]
        g[bottom + 1][x : x + 2] = [0x31D6] * 2
    g[0][13:16] = [0x316D, 0x316E, 0x316F]
    g[1][11:18] = [0x3165, 0x3166, 0x316E, 0x316E, 0x316E, 0x3166, 0x3167]
    g[2][11:18] = [0x316D] + [0x316E] * 5 + [0x316F]
    g[3][11:18] = [0x3175] + [0x3176] * 5 + [0x3177]
    g[2][18:21] = [0x402, 0x405, 0x405]
    for x, y in ((10, 1), (18, 1), (21, 3), (10, 4), (19, 4), (12, 5), (20, 5)):
        g[y][x] = 0x3004
    g[6][8], g[6][29] = 0x31D5, 0x31D7
    for y in range(7, 12):
        g[y][8], g[y][29] = 0x31DD, 0x31DF
    g[12][8], g[12][29] = 0x31E8, 0x31E9
    # Uma enseada contínua. Sempre é possível caminhar pela areia até a água.
    g[13] = [0x311D] * 8 + [0x312D] + [0x3115] * 20 + [0x312E] + [0x311D] * (W - 30)
    g[14][8:30] = [0x3114] + [0x3115] * 20 + [0x3116]
    g[15][8:30] = [0x311C] + [0x311D] * 20 + [0x311E]
    for x in (*range(8), *range(30, W)):
        for y in (12, 13):
            g[y][x] |= 0x400
    # Fachada 7x6 do porto de Lavender, com a soleira sobre a primeira tábua.
    for j, row in enumerate(HOUSE):
        g[9 + j][19:26] = [tile | (0x3000 if tile == DOOR else 0x400) for tile in row]
    # Passagem pela areia nas duas laterais. Uma rocha inteira fecha o
    # intervalo entre a praia e o farol. O barco fica à esquerda.
    g[15][21:24] = [0x31BD, 0x31BE, 0x31BF]
    for y in range(16, 21):
        g[y][21:24] = [0x31C5, 0x31C6, 0x31C7]
    g[21][21:24] = [0x11CD, 0x11CE, 0x11CF]
    quad(g, 24, 16, BOULDER)
    quad(g, 19, 19, BOAT)
    for j in range(3):
        g[18 + j][24:26] = [0x400 | (0x282 + j * 2 + i) for i in range(2)]

    for x, y in [
        (9, 32),
        (11, 33),
        (25, 37),
        (26, 39),
        (9, 53),
        (11, 54),
        (17, 62),
        (19, 63),
    ]:
        quad(g, x, y, BOULDER)
    island(
        g,
        19,
        23,
        [(2, 7), (1, 8), (0, 9), (0, 9), (0, 9), (0, 9), (1, 8), (2, 7), (3, 6)],
    )
    island(g, 10, 40, [(2, 4), (1, 5), (0, 6), (0, 6), (0, 6), (0, 6), (1, 5), (2, 4)])
    island(g, 28, 58, [(2, 8), (1, 9), (0, 10), (0, 10), (1, 9), (2, 8)])
    grove(g, 21, 25, 4)
    grove(g, 12, 42)
    g[59][31:36] = [0x31EB, 0x31E6, 0x31E6, 0x31E6, 0x31EA]
    g[60][31:36] = [0x31DF, 0x405, 0x3004, 0x405, 0x31DD]
    g[61][31:36] = [0x31E9, 0x31D6, 0x31D6, 0x31D6, 0x31E8]
    return g


LAMPS = (0x28F, 0x28D, 0x297, 0x28E, 0x29F, 0x2AF)
FACADE = (
    (0x3E4,) + (0x3E5,) * 5 + (0x3E6,),
    (0x3E7,) + (0x3E8,) * 5 + (0x3E9,),
    (0x3E7,) + (0x3E8,) * 5 + (0x3E9,),
    (0x3EA,) + (0x3EB,) * 5 + (0x3EC,),
    (0x3ED, 0x3E2, 0x3F2, 0x3F3, 0x3F4, 0x3E3, 0x3EE),
    (0x3EF, 0x3F0, 0x3F5, 0x3F6, 0x3F7, 0x3F0, 0x3F1),
)
CABIN = sorted(set(sum(FACADE, ())))
HOUSE = tuple(tuple(0x288 + CABIN.index(x) for x in row) for row in FACADE)
DOOR = HOUSE[5][3]
BOAT = tuple(0x1400 | (0x288 + len(CABIN) + i) for i in range(4))


def grove(g, x, y, width=2):
    # Banco de grama e areia, com uma ou duas árvores inteiras.
    for i in range(1, width + 1):
        g[y][x + i] = 0x31E6
        g[y + 3][x + i] = 0x31D6
    g[y][x], g[y][x + width + 1] = 0x31EB, 0x31EA
    g[y + 3][x], g[y + 3][x + width + 1] = 0x31E9, 0x31E8
    for j in (1, 2):
        g[y + j][x] = 0x31DF
        g[y + j][x + width + 1] = 0x31DD
    for i in range(1, width + 1, 2):
        g[y][x + i : x + i + 2] = [0x3280, 0x3281]
        g[y + 1][x + i : x + i + 2] = [0x41E, 0x41F]
        g[y + 2][x + i : x + i + 2] = [
            0x426 if i == 1 else 0x424,
            0x427 if i + 1 == width else 0x425,
        ]


def custom(read):
    # Copas com a linha de grama sob a árvore e farol sobre a água.
    blocks = [list(read(0x1E6)[:4]) + list(read(tree)[4:]) for tree in (0xE, 0xF)]
    blocks.extend(read(t) for t in LAMPS)
    return blocks


def vessel(rom, read, art, custom, attrs):
    # O sprite de Pallet mede 32x32. Como objeto ele ficaria centrado em
    # meia célula. Os quatro metatiles mantêm o casco e a colisão alinhados.
    from objetos import frames
    from types import SimpleNamespace

    game = SimpleNamespace(data=rom, defs={"event_objects": {"boat": 88}})
    _, (w, h, pixels, palette) = next(frames(game))
    assert (w, h) == (32, 32)
    assert len(pixels) == 512 and len(palette) == 32
    assert 640 + len(custom) == BOAT[0] & 1023
    first = 640 + len(art) // 32
    assert all(t >> 12 != 8 for block in custom for t in block)
    art.extend(pixels)
    for corner in (0, 2, 8, 10):
        overlay = [0x8000 | (first + corner + i) for i in (0, 1, 4, 5)]
        custom.append(list(read(SEA & 1023)[:4]) + overlay)
        attrs.append(0)
    return palette
