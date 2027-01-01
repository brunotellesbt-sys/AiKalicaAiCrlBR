"""Grades de Cinnabar. Blocos nativos de J489 e do banco residencial de Kanto."""

TOWN = (37, 8)
FLOORS = tuple((96, i) for i in range(112, 116))
LAYOUTS = (768, 769, 770, 771)
MART = (19, 16)
DOOR = (19, 11)
# Canto original e variante local sobre areia (banco secundário de J489).
MART_CORNERS = ((0x40, 0x2F2), (0x63, 0x2F3))
WIDTH, HEIGHT = 15, 10


def street(old):
    a = [list(line) for line in old]
    assert old[11][19] == 0x0462 and old[4][20] == 0x055b
    # Duas janelas de mansarda, friso, andar de janelas e pórtico.
    # A fileira superior admite trânsito por trás da fachada.
    facade = [
        [0x3290, 0x328F, 0x3291, 0x328F, 0x3292],
        [0x698, 0x697, 0x699, 0x697, 0x69A],
        [0x69B, 0x69C, 0x68D, 0x69C, 0x68E],
        [0x69B, 0x69D, 0x68B, 0x68C, 0x68E],
        [0x6A3, 0x6A5, 0x3293, 0x694, 0x696],
        [0x3010, 0x329E, 0x329F, 0x32A6, 0x3011],
    ]
    for y, row in enumerate(facade, 7):
        a[y][17:22] = row
    for y in range(8, 13):
        a[y][22] = 0x3008 + y % 2
    # Prolongar a rua do cais com uma pequena praça ao redor do Mart.
    a[12][17] = a[12][21] = 0x3004
    a[13][11:23] = [0x30FF] + [0x30D1] * 11
    a[14][14:23] = [0x30D9] * 9
    # O navio é um sprite de 64 px. Preservar a água sob toda a proa.
    a[15][15:24] = [0x1124] + [0x30D9] * 7 + [0x112A]
    a[16][15:24] = [0x152C] + [0x30D9] * 7 + [0x112A]
    a[17][15:24] = [0x152C] + [0x30D9] * 6 + [0x1120, 0x1131]
    a[18][15:22] = [0x1530] + [0x1123] * 6
    a[19][20:22] = [0x11D9, 0x11D2]
    # Conservar as quatro fileiras e o comportamento da porta da loja.
    for y in range(4):
        a[y + 13][17:21] = old[y + 8][17:21]
    for x, (source, dest) in zip((17, 20), MART_CORNERS, strict=True):
        assert a[16][x] == 0x400 | source
        a[16][x] = 0x400 | dest
    return a


def floor(n):
    a = [[0x3001] * WIDTH for _ in range(HEIGHT)]
    a[0] = [0x420] * WIDTH
    a[1] = [0x428] * WIDTH
    a[2] = [0x3009] * WIDTH

    def put(x, y, *lines):
        for i, row in enumerate(lines):
            assert 0 <= x <= WIDTH - len(row) and 0 <= y + i < HEIGHT
            a[y + i][x:x + len(row)] = row

    def book(x):
        put(x, 0, [0x42B, 0x42C], [0x433, 0x434], [0x303B, 0x303C])

    def window(x):
        put(x, 0, [0x421, 0x422], [0x429, 0x42A])

    def plant(x, y):
        put(x, y, [0x3047], [0x44F])

    def calendar(x):
        put(x, 0, [0x496], [0x4A6])

    def rug(x, y, w, h):
        put(x, y, [0x3043] + [0x3044] * (w - 2) + [0x3046],
            *([[0x3053] + [0x3045] * (w - 2) + [0x3056]] * (h - 2)),
            [0x305B] + [0x305C] * (w - 2) + [0x305E])

    def dining(x, y):
        put(x, y, [0x304B, 0x44C, 0x44D, 0x304E],
            [0x3054, 0x454, 0x455, 0x3055])

    if n < 4:  # Subida pela direita
        put(12, 1, [0x428, 0x416, 0x417], [0x301D, 0x41E, 0x41F],
            [0x3025, 0x3026, 0x3027])
    if n > 1:  # Descida pela esquerda
        put(0, 1, [0x415, 0x428, 0x428], [0x405, 0x406, 0x3007],
            [0x40D, 0x40E, 0x300F])

    if n == 1:
        book(0)
        window(3)
        calendar(7)
        window(9)
        rug(5, 3, 5, 6)
        plant(4, 3)
        plant(10, 3)
        plant(4, 8)
        plant(10, 8)
        a.append([0x408] * WIDTH)
        a[-1][6:9] = [0x41A, 0x41B, 0x41C]
        put(6, 9, [0x3012, 0x3013, 0x3014])
    elif n == 2:
        for x in (3, 5, 8, 10):
            book(x)
        calendar(7)
        rug(1, 5, 6, 4)
        dining(2, 6)
        rug(8, 5, 6, 4)
        dining(9, 6)
        plant(0, 8)
        plant(14, 8)
    elif n == 3:
        window(3)
        window(9)
        put(6, 0, [0x42E, 0x42F], [0x436, 0x437], [0x303E, 0x303F])
        rug(3, 4, 9, 5)
        dining(5, 5)
        plant(1, 5)
        plant(13, 5)
        plant(6, 8)
        plant(8, 8)
    else:
        book(3)
        window(6)
        calendar(8)
        book(9)
        window(12)
        rug(2, 4, 7, 5)
        dining(3, 5)
        rug(10, 3, 5, 4)
        put(12, 3, [0x3280, 0x3281], [0x682, 0x683], [0x684, 0x685])
        plant(10, 6)
        plant(14, 6)
        plant(0, 8)
    return a
