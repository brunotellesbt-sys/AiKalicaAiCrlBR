"""Sand perimeter and intact cliff shared by the Lavender pilot and the source build."""

# Row spans from the north waterline down to the Surf landing.
SHORE = [
    (31, 37),
    (30, 39),
    (28, 40),
    (28, 41),
    (27, 42),
    (27, 42),
    (26, 42),
    (25, 43),
    (25, 43),
    (25, 43),
    (25, 43),
    (26, 43),
    (26, 42),
    (27, 42),
    (29, 41),
    (31, 39),
]


def island(entry, cave_word):
    land = {(x, y) for y, (lo, hi) in enumerate(SHORE, 7) for x in range(lo, hi + 1)}
    sand = {}
    for x, y in land:
        n, s, w, e = (
            (x + i, y + j) in land for i, j in [(0, -1), (0, 1), (-1, 0), (1, 0)]
        )
        # Outer and inner shoreline corners, all at land elevation.
        if not n:
            block = 0x310C if not w else 0x310E if not e else 0x310D
        elif not s:
            block = 0x311C if not w else 0x311E if not e else 0x311D
        elif not w:
            block = 0x3114
        elif not e:
            block = 0x3116
        else:
            corners = [
                tile
                for dx, dy, tile in [
                    (-1, -1, 0x3125),
                    (1, -1, 0x3126),
                    (-1, 1, 0x312D),
                    (1, 1, 0x312E),
                ]
                if (x + dx, y + dy) not in land
            ]
            assert len(corners) <= 1
            block = corners[0] if corners else 0x3115
        sand[x, y] = block

    rock = {}
    for dy, half in enumerate([2, 3, 4, 5, 5, 5, 5, 4, 3], -8):
        for dx in range(-half, half + 1):
            tile = cave_word(16 + dx, 17 + dy)
            if dx == half:
                tile = {0x475: 0x4A2, 0x47D: 0x4AA}.get(tile, tile)
            assert tile == 0x30A9 if (dx, dy) == (0, 0) else tile & 0xC00
            pos = entry[0] + dx, entry[1] + dy
            assert sand.pop(pos) == 0x3115
            rock[pos] = tile
    assert len(rock) == 81
    return sand, rock
