"""Geometry for the private Route 114 experiment. Same native banks as 114 and 115."""

SIZE = 40
WATER, WAVE, REEF = 0x1170, 0x1189, 0x15F9


def estuary(coast):
    # Origin (-40, 0) relative to 114. The west border continues 115's water.
    land = [[0x641] * SIZE for _ in range(SIZE)]

    def put(x, y, *words):
        assert 0 <= y < SIZE and 0 <= x < x + len(words) <= SIZE
        land[y][x : x + len(words)] = words

    def native(x, y, route, left, top, w, h):
        for j in range(h):
            put(x, y + j, *(coast.word((0, route, i, top + j)) for i in range(left, left + w)))

    # Northern wood and the layered Fallarbor cliff. Keep the eastern ends
    # aligned with 114, including the two vertical faces on the far side.
    for x in range(SIZE):
        for y in range(7):
            put(x, y, coast.word((0, 29, x % 2, y)))
        put(x, 7, 0x71E)
        for y in range(8, 16):
            put(x, y, 0x669)
        for y in range(16, 19):
            put(x, y, WAVE if y == 16 else WATER)
    for x, y, length in [(6, 9, 4), (8, 10, 4), (25, 8, 3), (26, 10, 2), (27, 11, 2)]:
        put(x, y, 0x668)
        for j in range(1, length):
            put(x, y + j, 0x670)
        put(x, y + length, 0x678)

    # A basalt spur divides the bend from the mouth. Off the west bank the
    # original sea border of 115 is visible through the same native bank.
    for y in range(16, 39):
        if y < 19:
            put(0, y, REEF)
            continue
        put(0, y, *([WATER] * 23))
        put(0, y, REEF)
    # Native lip on the inside of the river, with its own tiles on the
    # water side. The two outside corners are the same ones as 114 (29,26).
    put(11, 19, 0x1178)
    put(12, 19, *([0x3671] * 28))

    put(11, 20, 0x1192, 0x620, *([0x621] * 27))
    for y in range(21, 24):
        put(11, y, 0x1192, 0x628)
    for y in range(21, 24):
        put(13, y, *([0x641] * 10))
    put(11, 24, 0x119A, *([WAVE] * 10), 0x1181)
    for y in range(25, 32):
        put(22, y, 0x1192, 0x628)
    put(23, 24, 0x620, *([0x621] * 16))
    for y in range(25, 33):
        put(27, y, 0x643)
    for y in range(28, 33):
        put(33, y, 0x643)
    put(27, 27, 0x63B, *([0x63C] * 5), 0x633)
    put(27, 32, 0x64B, *([0x64C] * 5), 0x633)
    for y in range(33, 40):
        put(33, y, 0x643)
    # A diagonal chain of real water boulders forces an eastward turn.
    # Never use the two crest quarters in isolation.
    for x, y in [
        (2, 17),
        (7, 20),
        (4, 23),
        (1, 26),
        (3, 26),
        (5, 27),
        (7, 27),
        (9, 27),
        (11, 28),
        (13, 28),
        (15, 28),
        (19, 25),
        (5, 34),
        (9, 32),
    ]:
        native(x, y, 30, 1, 21, 2, 2)

    # Native 115 sand lip and cliff along the downstream shelf. The sand
    # has no grass landing. The interior is occupied by full trees.
    lip = (20, 16, 13, 10, 6, 2, 0)
    for y, r in enumerate(lip, 32):
        east = 22 if y == 32 else lip[y - 33]
        put(r, y, 0x111B, *([0x351C] * (east - r - 1)), 0x353D)
        if y > 32:
            put(east + 1, y, *([0x3524] * (22 - east)))
        put(23, y, 0x640, 0x643, 0x643)
    put(27, 32, 0x641, 0x641)
    for y, r in enumerate(lip[:-1], 33):
        put(r + 1, y, 0x480, 0x54D3, *([0x5402] * (20 - r)))
        if y > 33:
            last = lip[y - 34]
            put(last + 2, y, *([0x4C6] * (21 - last)))
    put(0, 37, WATER)
    native(1, 39, 30, 1, 0, 39, 1)
    put(1, 39, 0x480, 0x54D3, 0x5402)
    put(0, 39, 0x1123)
    return [v for row in land for v in row]


def marker(x, y):
    # Keep 114 and 115 unchanged. The channel follows the upper bank
    # upstream, then rounds the rock chain between the two parallel arms.
    if y <= 23:
        return 16 + 256 * 76
    upstream = y <= 26 or (y == 27 and x >= 11) or (y <= 29 and x >= 17)
    if upstream:
        return 16 + sum(x >= t for t in (12, 14, 16, 17)) + 256 * 76
    return 20 + 256 * 76


def edited(pos):
    g, m, x, y = pos
    if (g, m) == (96, 7):
        return 0 <= x < SIZE and 0 <= y < SIZE
    return pos in ((0, 29, 0, 16), (0, 29, 0, 17), (0, 29, 0, 18), (0, 30, 0, 0))


def local_path(coast):
    """End at the first modified tile of 115. Use both new openings in 114."""
    from costa import REVERSE, RIVER

    path = "LDRDL" + "L" * 28 + "D" * 9 + "R" * 6 + "D" * 4 + "L" * 9 + "DDLLLLDDDLLDLLDDD"
    start = RIVER
    for key in path:
        end = coast.adjacent(start, key)
        if end is None or not edited(end):
            raise ValueError(("outside the estuary", start, key, end))
        coast.step(start, key)
        start = end
    if start != (0, 30, 0, 0) or len(path) != 78:
        raise ValueError(start)
    return path + "".join(REVERSE[k] for k in reversed(path))
