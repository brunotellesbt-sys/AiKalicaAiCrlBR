"""Recortes da própria Cerulean e calçamento de Circuit Town."""

ROUTE = (37, 44)
NORTH, CENTER, LINK, MART, *FLATS = [(96, n) for n in range(98, 108)]
OFFSET = 36
W, H = 36, 18
# Ordem estável dos quatro eventos da rua. Interior, porta, índice do tapete.
DOORS = [(CENTER, 14, 1), (MART, 23, 1), (FLATS[0], 5, 0), (FLATS[3], 29, 0)]


def approach(a):
    # Duas fileiras de calçada, no eixo da abertura na cerca. Conservar
    # o item oculto (58,6), a casa, o PC, os dois lagos e o porto.
    for y in range(7):
        a[y][56:58] = [0x316A, 0x316C]
    a[6][56:58] = [0x316B] * 2
    a[0][55], a[0][58] = 0x47D, 0x47B
    # A copa do meio vai para a rua de cima. Acabar as duas árvores vizinhas.
    a[2][55], a[3][55] = 0x41F, 0x427
    a[2][58], a[3][58] = 0x41E, 0x426
    a[4][55], a[4][58] = 0x4EF, 0x4E7
    return a


def street(city):
    # Mesmo tileset das duas margens. As últimas casas da grade se alinham
    # com o paredão do alto da praça, sem mover as coordenadas antigas.
    a = [[0x3008 + (x + y) % 2 for x in range(W)] for y in range(H)]

    def put(x, y, *rows):
        for dy, row in enumerate(rows):
            assert 0 <= x and x + len(row) <= W and y + dy < H
            a[y + dy][x : x + len(row)] = row

    def tree(x, y):
        put(x, y, [0x300E, 0x300F], [0x041E, 0x041F], [0x426, 0x427])

    def flowers(y, *xs):
        for x in xs:
            a[y][x] = 0x3004

    # Paredão de fundo. As laterais encontram a borda de rocha J516.
    a[0] = [0x471] * W
    a[1] = [0x471, 0x4B2] + [0x47C] * (W - 4) + [0x4B3, 0x471]
    for y in range(2, H - 1):
        a[y][0:2] = [0x471, 0x473]
        a[y][-2:] = [0x472, 0x471]
    a[-1] = [0x471, 0x4BA] + [0x469] * (W - 4) + [0x4BB, 0x471]
    a[-1][19], a[-1][22] = 0x46A, 0x468
    # Os blocos de borda e a soleira são os da cidade vizinha. Cada
    # fachada tem três faixas completas de janelas e só uma porta.
    for x in (3, 27):
        top = [row[13:20] for row in city[14:18]]
        windows = [0x73A] + [0x73B] * 5 + [0x73C]
        sill = [0x73A, 0x73D, 0x73E, 0x73B, 0x73D, 0x73E, 0x73C]
        roof = [0x32A0] + [0x32A1] * 5 + [0x32A2]
        put(
            x,
            3,
            roof,
            top[1],
            [0x6B0] + [0x6B1] * 5 + [0x6B2],
            sill,
            windows,
            sill,
            windows,
            top[3],
        )
        a[9][x + 2] = top[2][2]
    put(12, 7, *[row[20:25] for row in city[16:20]])
    put(21, 7, *[row[27:31] for row in city[25:29]])
    # Jardim central entre o Centro e a loja.
    for x in (11, 13, 15, 17, 19, 21, 23):
        tree(x, 2)
    for x in range(11, 25):
        a[5][x] = 0x4E7
    for x in (11, 17, 20, 25):
        a[10][x] = 0x739
    for x in (18, 19):
        a[8][x] = 0x405
        a[9][x] = 0x405
    flowers(6, 11, 12, 13, 17, 20, 22, 23, 24)
    flowers(10, 18, 19)
    for y, left, mid, right in [
        (11, 0x3162, 0x3163, 0x3164),
        (12, 0x316A, 0x316B, 0x316C),
        (13, 0x3172, 0x3173, 0x3174),
    ]:
        put(3, y, [left] + [mid] * 29 + [right])
    for _, x, _ in DOORS:
        a[11][x] = 0x316B
    a[13][20:22] = [0x316B] * 2
    for y in range(14, H):
        a[y][20:22] = [0x316A, 0x316C]
    for x in (3, 7, 12, 16, 24, 28, 31):
        tree(x, 14)
    flowers(14, 5, 6, 10, 11, 14, 15, 22, 23, 26, 27, 30)
    for x in (9, 19, 22, 30):
        a[15][x] = 0x739

    return a


def flat(i, base):
    floor = i % 3
    # Reutilizar os módulos residenciais do #334, inclusive os patamares,
    # com uma grade privada por andar. O terceiro piso termina na descida.
    n = (1, 2, 3, 3, 1, 2)[i]
    a = base(n)
    stairs = base(floor + 1)
    for y in (0, 1):
        a[y][:5] = stairs[y][:5]
    a[-1][3:5] = stairs[-1][3:5]
    if floor == 2:
        a[0][:5] = [0x728, 0x729, 0x72A, 0x738, 0x739]
        a[1][:5] = [0x730, 0x219, 0x732, 0x740, 0x741]
    if i in (0, 2, 4):
        # Passadeira na sala de entrada.
        for j, row in enumerate(
            (
                [0x3394, 0x3395, 0x3396],
                [0x339C, 0x339D, 0x339E],
                [0x33A4, 0x33A5, 0x33A6],
            )
        ):
            a[3 + j][1:4] = row
    return a


def walls(tiles):
    """Cinco módulos de parede com as janelas locais, sem telhado entre pisos."""
    for src in (0x2B8, 0x2B9, 0x2BA, 0x2B6, 0x2B7):
        b = tiles(src)
        if src <= 0x2BA and src >= 0x2B8:
            yield b[:8] + b[8:12] * 2
        else:
            yield b[:4] * 2 + b[8:12] + bytes(4)
