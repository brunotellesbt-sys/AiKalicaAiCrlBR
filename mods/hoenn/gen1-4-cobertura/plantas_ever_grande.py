"""Plantas de Ever Grande com o banco dos apartamentos da campanha."""

TOWN, OLD, SHOP = (0, 8), (14, 7), (96, 95)
FLOORS = ((86, 0), (86, 1), (96, 96), (96, 97))
LAYOUT = 475
MODELS = ((11, 13), (11, 14), (11, 14), (11, 15))


def fachada(a):
    # Manter a porta e a base. Os cantos altos têm fundo de rocha.
    for y in range(2):
        a[39 + y][13:17] = a[45 + y][13:17]
    for y in (41, 43, 45):
        a[y][13:17] = [0x56B6, 0x56B7, 0x56B7, 0x56B8]
        a[y + 1][13:17] = [0x56BA, 0x56BD, 0x56BD, 0x56BB]
    for y, i in enumerate([0, 1, 2, 3, 2], 39):
        a[y][13] = 0x56D0 + i
    a[39][16] = 0x56D4
    a[40][16] = 0x56D5
    return a


def planta(n):
    w, h = (18, 12) if n == 4 else (14, 9)
    a = [[0x332C] * w for _ in range(h)]

    def put(x, y, *rows):
        for dy, row in enumerate(rows):
            assert x + len(row) <= w
            a[y + dy][x : x + len(row)] = row

    def palm(x, y):
        put(x, y, [0x746], [0x74F])

    def couch(x, y):
        put(x, y, [0x754, 0x737, 0x755], [0x75C, 0x33F, 0x75D])

    def blue(x, y, w, h):
        put(
            x,
            y,
            [0x3394] + [0x3395] * (w - 2) + [0x3396],
            *([[0x339C] + [0x339D] * (w - 2) + [0x339E]] * (h - 2)),
            [0x33A4] + [0x33A5] * (w - 2) + [0x33A6],
        )

    def book(x):
        put(x, 0, [0x779, 0x77A], [0x781, 0x782], [0x3389, 0x338A])

    def dining(x, y):
        put(x, y, [0x3344, 0x76A, 0x76B, 0x3345], [0x3344, 0x772, 0x773, 0x3345])

    def kitchen(x):
        put(
            x, 0, [0x778, 0x738, 0x738], [0x780, 0x756, 0x757], [0x3388, 0x335E, 0x335F]
        )

    def window(x):
        put(x, 0, [0x739], [0x741])

    a[0] = [0x738] * w
    a[1] = [0x740] * w
    for i in range(2, h):
        a[i][0] = a[i][6] = 0x332B
    a[2] = [0x332B] * w
    a[-1] = [0x332B] * w
    if n == 1:
        put(2, 0, [0x728, 0x729, 0x72A], [0x730, 0x20B, 0x732])
        put(3, h - 1, [0x34C, 0x34D])
    elif n == 4:
        put(0, 0, [0x728, 0x729, 0x72A], [0x730, 0x219, 0x732])
    else:
        put(
            0,
            0,
            [0x728, 0x729, 0x75A, 0x729, 0x72A],
            [0x730, 0x20B, 0x762, 0x219, 0x732],
        )
    put(5, 0, [0x6D7], *([[0x700]] * (h - 5)), [0x6DF], [0x6E7])
    if n == 1:
        window(8)
        window(10)
        kitchen(11)
        dining(9, 4)
        palm(0, 5)
        palm(13, 7)
        book(6)
    elif n == 2:
        kitchen(6)
        window(9)
        window(10)
        book(12)
        couch(10, 3)
        put(
            8, 5, [0x337B] + [0x337C] * 3 + [0x337D], [0x338B] + [0x338C] * 3 + [0x338D]
        )
        palm(4, 6)
        palm(13, 7)
    elif n == 3:
        book(6)
        window(8)
        window(11)
        window(12)
        put(9, 0, [0x766, 0x767], [0x76E, 0x76F], [0x3376, 0x3377])
        dining(7, 4)
        palm(0, 5)
        palm(13, 3)
        put(11, 6, [0x768, 0x769], [0x770, 0x771])
    else:
        # Cobertura com passadeira, janelas, sala de jantar e coleção de pedras.
        window(3)
        window(4)
        book(6)
        book(16)
        for i in (8, 9, 10, 13, 14, 15):
            window(i)
        put(11, 0, [0x766, 0x767], [0x76E, 0x76F], [0x3376, 0x3377])
        for x, y in (
            (0, 4),
            (4, 4),
            (0, 10),
            (4, 10),
            (6, 3),
            (17, 3),
            (6, 10),
            (17, 10),
        ):
            palm(x, y)
        blue(1, 4, 3, 6)
        couch(7, 3)
        couch(14, 3)
        blue(7, 5, 10, 3)
        dining(10, 8)
        put(7, 9, [0x748])
        put(16, 9, [0x748])
    return a
