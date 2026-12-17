"""Local curve from the lower arm of Route 114 to the north face of 92.74."""

WIDTH, HEIGHT = 22, 31
SEA, RIVER, MOUTH = 0x5C4A, 29, 0x6007
OFFSET = 17
WATER, WAVE, REEF = 0x1170, 0x1189, 0x15F9


def blocks():
    land = [[0x641] * WIDTH for _ in range(HEIGHT)]

    def put(x, y, *words):
        assert 0 <= x <= WIDTH - len(words) and 0 <= y < HEIGHT
        land[y][x : x + len(words)] = words

    # Continue the woodland of the north cliff. Its two shelves descend
    # towards the water. Individual fissures have a top, shaft and foot.
    for x in range(WIDTH):
        for y in range(7):
            put(x, y, 0x66B + x % 2 + 8 * (y % 2))
        put(x, 6, 0x60F - x % 2)
        put(x, 7, 0x71E)
        for y in range(8, 16):
            put(x, y, 0x669)
        put(x, 16, WAVE)
        for y in range(17, HEIGHT):
            put(x, y, WATER)
    for x, y, size in [
        (2, 8, 4),
        (3, 10, 3),
        (8, 8, 2),
        (11, 11, 3),
        (17, 8, 4),
        (18, 9, 4),
    ]:
        put(x, y, 0x668)
        for j in range(1, size):
            put(x, y + j, 0x670)
        put(x, y + size, 0x678)
    # East bank continues the lip and shoulder at (0,19) of Route 114.
    put(11, 19, 0x1178, *([0x3671] * 10))
    put(11, 20, 0x1192, 0x620, *([0x621] * 9))
    for y in range(21, 24):
        put(11, y, 0x1192, 0x628, *([0x641] * 9))
    put(12, 23, 0x648, 0x649, 0x649, 0x649, 0x633, 0x641, 0x641, 0x641, 0x641, 0x641)
    put(11, 24, 0x119A, WAVE, WAVE, REEF, 0x1581)
    for y in range(24, 27):
        put(16, y, 0x640, 0x641, 0x641, 0x641, 0x641, 0x641)
    for y in range(25, 28):
        put(15, y, 0x1592)
    put(16, 27, 0x648, *([0x649] * 5))
    put(15, 28, 0x159A, *([0x1589] * 6))
    for y in range(25, 31):
        put(14, y, REEF)
    # Beyond the natural reef, the outer water is scenery.
    for y in range(29, 31):
        put(15, y, *([0x1570] * 7))
    # A solid volcanic spur in the northwest and whole offshore boulders.
    for y in range(16, HEIGHT):
        put(0, y, REEF)
    for x, y in [
        (1, 16),
        (3, 17),
        (7, 17),
        (20, 16),
        (2, 21),
        (4, 22),
        (8, 22),
        (1, 25),
        (4, 27),
        (9, 27),
    ]:
        put(x, y, 0x748, 0x749)
        put(x, y + 1, 0x750, 0x751)
    for x in range(14):
        if x not in (6, 7, 8):
            put(x, 30, REEF)
    return [w for row in land for w in row]


def marker(x, y):
    return (14 + x // 8) | (77 << 8)
