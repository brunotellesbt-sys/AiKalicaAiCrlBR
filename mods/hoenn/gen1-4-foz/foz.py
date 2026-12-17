"""Duas curvas entre a margem da Rota 114 e a entrada norte do recife 92.69."""

SEA = 0x1170
REEF = 0x15F9
WAVE = 0x1189
ROCK = (0x748, 0x749, 0x750, 0x751)
# Coordenadas físicas da ligação. A primeira sala fica oito linhas abaixo do início da 114.
ROOMS = [(112, 553, 63, 32), (128, 585, 7, 31)]
PORTS = [(0, 29, 0, 17), (0, 29, 0, 18)] + [(92, 69, x, 0) for x in (2, 3, 4, 5)]


def terrain():
    # O mar atrás do recife continua animado. A área exterior não é navegável.
    a = [[0x1570] * 63 for _ in range(32)]
    b = [[0x1570] * 7 for _ in range(31)]

    def row(y, x, *tiles):
        assert 0 <= x < x + len(tiles) <= 63
        a[y][x : x + len(tiles)] = tiles

    def rock(x, y, land=a):
        for j in range(2):
            for i in range(2):
                land[y + j][x + i] = ROCK[j * 2 + i]

    # Parede em degraus, com a faixa de bosque recuada acima da água.
    for x in range(63):
        for y in range(8):
            a[y][x] = 0x669
        a[8][x] = WAVE
        for y in range(9, 32):
            a[y][x] = SEA
    for x, y, h in [
        (4, 2, 4),
        (5, 4, 3),
        (17, 1, 3),
        (19, 3, 3),
        (20, 4, 3),
        (34, 1, 4),
        (36, 4, 3),
        (52, 3, 3),
        (53, 4, 3),
        (60, 1, 4),
    ]:
        a[y][x] = 0x668
        for i in range(1, h):
            a[y + i][x] = 0x670
        a[y + h][x] = 0x678
    for l, r, depth in [(0, 14, 4), (18, 32, 2), (38, 50, 4), (54, 60, 2)]:
        for x in range(l, r):
            for y in range(depth):
                a[y][x] = 0x66B + (x % 2) + (y % 2) * 8
            a[depth][x] = 0x60E + (x % 2)
            a[depth + 1][x] = 0x71E
    # O paredão termina em água corrente na altura da 114.
    a[6][62] = 0x668
    a[7][62] = 0x670
    a[8][62] = 0x678
    a[9][62] = WAVE
    # Península sul. O contorno muda de altura em três patamares.
    for y in range(11, 32):
        for x in range(35, 63):
            a[y][x] = 0x641
    row(11, 34, 0x1178, *([0x3671] * 28))
    row(12, 34, 0x1192, 0x620, *([0x621] * 27))
    for y in range(13, 32):
        row(y, 34, 0x1192, 0x628)
    for start, end, top in [(39, 49, 15), (43, 56, 24)]:
        for x in range(start, end):
            a[top][x] = 0x63C
        a[top][start] = 0x63B
        a[top][end] = 0x63D
        for y in range(top + 1, top + 5):
            a[y][start] = 0x643
            a[y][end] = 0x645
        a[top + 5][start] = 0x64B
        a[top + 5][end] = 0x64D
        for x in range(start + 1, end):
            a[top + 5][x] = 0x64C
    # Encontro entre a escarpa e o mar, abrigado por pedras completas.
    for x in range(3, 34):
        for y in range(8, 32):
            if x < 5 or (y >= 27 and x not in range(17, 22)):
                a[y][x] = 0x1570
    # A linha de costa sob o bosque continua até o limite visível a oeste.
    for y in range(9, 27):
        a[y][4] = REEF
    for y in range(8, 32):
        for x in range(4):
            a[y][x] = 0x1570
    for x in range(4):
        a[8][x] = 0x1589
    for x in range(4, 34):
        if not 17 <= x <= 21:
            a[26][x] = REEF
    for y in range(26, 32):
        a[y][16] = a[y][22] = REEF
    # Banco de pedras ligando a ponta ao lado leste. Dobra para oeste e depois para sul.
    for x in range(11, 34):
        a[17][x] = REEF
    for x, y in [
        (7, 10),
        (13, 13),
        (20, 9),
        (26, 13),
        (29, 10),
        (40, 9),
        (49, 8),
        (56, 9),
        (11, 16),
        (16, 16),
        (18, 17),
        (23, 17),
        (30, 16),
        (33, 16),
        (7, 21),
        (13, 20),
        (23, 21),
        (28, 23),
        (31, 19),
        (10, 25),
        (24, 25),
        (31, 25),
    ]:
        rock(x, y)
    rock(3, 8)
    rock(3, 16)
    rock(3, 22)
    rock(5, 25)
    # Pontas do paredão. A rocha inteira permanece acima da linha superior.
    # Um recife contínuo encontra o último rochedo antes da escarpa.
    for y in range(31):
        b[y][0] = b[y][6] = REEF
        for x in range(1, 6):
            b[y][x] = SEA
    for x, y in [(0, 4), (5, 10), (0, 15), (0, 17), (5, 22), (0, 27)]:
        rock(x, y, b)
    b[30][5] = REEF
    return [[tile for row in room for tile in row] for room in (a, b)]
