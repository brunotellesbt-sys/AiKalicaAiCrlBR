"""Floor plans and independent sightline checks for Journey rooms 87.0–7."""

import itertools
from collections import deque

# Each path starts on the existing double door. End one step from the leader.
# A watch point is (path x, path y, facing). Facing follows native movement IDs.
VECTORS = {7: (0, -1), 8: (0, 1), 9: (-1, 0), 10: (1, 0)}
SPECS = [
    (
        "MORTY",
        41,
        53,
        [(20, 52), (20, 32), (13, 32), (13, 36), (7, 36), (7, 26), (20, 26), (20, 4)],
        [(20, 43, 10), (20, 38, 9), (20, 22, 9), (20, 12, 10)],
    ),
    (
        "WHITNEY",
        43,
        53,
        [(21, 52), (21, 41), (38, 41), (38, 15), (11, 15), (11, 33), (29, 33)],
        [(27, 41, 7), (38, 26, 9), (23, 15, 8), (11, 24, 10)],
    ),
    (
        "STEVEN",
        39,
        65,
        [
            (19, 64),
            (19, 54),
            (9, 54),
            (9, 39),
            (22, 39),
            (22, 47),
            (29, 47),
            (29, 34),
            (34, 34),
            (34, 22),
            (14, 22),
            (14, 3),
            (18, 3),
        ],
        [(9, 47, 10), (18, 39, 7), (34, 29, 10), (14, 14, 10)],
    ),
    (
        "BUGSY",
        55,
        57,
        [(27, 56), (27, 36), (35, 36), (35, 23), (43, 23), (43, 4)],
        [(27, 46, 9), (27, 40, 10), (35, 29, 9), (43, 14, 10)],
    ),
    (
        "CANDICE",
        47,
        65,
        [
            (23, 64),
            (23, 52),
            (12, 52),
            (12, 39),
            (23, 39),
            (23, 29),
            (31, 29),
            (31, 18),
            (23, 18),
            (23, 4),
        ],
        [(17, 52, 8), (12, 45, 9), (23, 34, 10), (23, 12, 9)],
    ),
    (
        "CLAIR",
        41,
        63,
        [(20, 62), (20, 52), (9, 52), (9, 20), (26, 20), (26, 3), (21, 3)],
        [(14, 52, 7), (9, 40, 9), (9, 28, 10), (15, 20, 8)],
    ),
    (
        "KAREN",
        51,
        61,
        [
            (25, 60),
            (25, 49),
            (11, 49),
            (11, 31),
            (21, 31),
            (21, 41),
            (36, 41),
            (36, 19),
            (25, 19),
            (25, 24),
        ],
        [(18, 49, 8), (11, 39, 9), (29, 41, 7), (36, 30, 10)],
    ),
    (
        "OAK",
        51,
        59,
        [
            (25, 58),
            (25, 46),
            (29, 46),
            (29, 41),
            (25, 41),
            (25, 31),
            (21, 31),
            (21, 33),
            (15, 33),
            (15, 26),
            (25, 26),
            (25, 13),
            (11, 13),
            (11, 4),
        ],
        [(25, 50, 10), (25, 36, 9), (25, 21, 10), (18, 13, 8)],
    ),
]
# Cap, wall fill, floor, route for the eight private tilesets.
MATERIALS = [
    (0, 3, 5, 7),
    (0, 3, 4, 5),
    (0, 3, 4, 7),
    (0, 2, 3, 8),
    (0, 2, 4, 6),
    (4, 13, 14, 18),
    (0, 3, 4, 5),
    (0, 2, 3, 9),
]
DIRECTIONS = tuple(VECTORS.values())


def line(a, b):
    x, y = a
    u, v = b
    assert (x == u) != (y == v)
    for i in range(abs(x - u) + abs(y - v)):
        yield x, y
        x += (x < u) - (x > u)
        y += (y < v) - (y > v)


def steps(path):
    return [p for a, b in itertools.pairwise(path) for p in line(a, b)] + [path[-1]]


def flood(cells, start):
    if start not in cells:
        return set()
    seen = {start}
    todo = deque(seen)
    while todo:
        x, y = todo.popleft()
        for dx, dy in DIRECTIONS:
            p = (x + dx, y + dy)
            if p in cells and p not in seen:
                seen.add(p)
                todo.append(p)
    return seen


def ray(x, y, facing):
    dx, dy = VECTORS[facing]
    return [(x + i * dx, y + i * dy) for i in range(1, 7)]


# Player faces toward the leader. Steven and Clair use side entrances.
FACING = {2: 10, 5: 9, 6: 8}


def leader(index):
    x, y = SPECS[index][3][-1]
    dx, dy = VECTORS[FACING.get(index, 7)]
    return x + dx, y + dy


def layout(index):
    name, w, h, path, gates = SPECS[index]
    c = w // 2
    lx, ly = leader(index)
    reserved = {(lx, ly), (c + 4, h - 3)}
    cells = set()
    trail = set(steps(path))
    props = {}

    def rect(x, y, u, v):
        cells.update((a, b) for a in range(x, u + 1) for b in range(y, v + 1))

    def court(x, y, rx, ry, clip=2):
        for k in range(-ry, ry + 1):
            radius = rx - max(0, abs(k) - ry + clip)
            rect(x - radius, y + k, x + radius, y + k)

    def block(x, y, u, v):
        cells.difference_update(
            (a, b) for a in range(x, u + 1) for b in range(y, v + 1)
        )

    def stamp(x, y, *rows):
        for j, row in enumerate(rows):
            for i, tile in enumerate(row):
                a, b = x + i, y + j
                assert (a, b) in cells and (a, b) not in props, (name, a, b, "stamp")
                props[a, b] = tile

    def pair(x, y):
        t = 4 if index == 3 else 6
        stamp(x, y, [t, t + 1], [t + 2, t + 3])

    def post(x, y):
        stamp(x, y, [6], [7], [8])

    def desk(x, y):
        stamp(x, y, [5, 6], [8, 9])

    def lab(x, y):
        stamp(x, y, [4, 5, 5], [6, 7, 8], [10, 11, 12])

    def dragon(x, y):
        stamp(x, y, [15, 16], [17, 14], [19, 20])

    for x, y in trail:
        rect(x - 1, y - 1, x + 1, y + 1)
    rect(c - 8, h - 7, c + 8, h - 2)
    if index != 6:
        rect(lx - 7, ly, lx + 7, ly + 5)
    if index == 0:
        # Central shrine with two equivalent stairways and four distinct thresholds.
        court(20, 48, 10, 3)
        # Two side crypts. Descend around the raised plinth before climbing again.
        court(20, 26, 15, 2, 1)
        rect(12, 31, 28, 33)
        for left in (5, 31):
            rect(left, 25, left + 4, 37)
        rect(6, 35, 14, 37)
        rect(26, 35, 34, 37)
        rect(12, 32, 14, 36)
        rect(26, 32, 28, 36)
        trail.update(
            steps([(20, 32), (27, 32), (27, 36), (33, 36), (33, 26), (20, 26)])
        )
        court(20, 17, 9, 3)
        court(20, 6, 10, 3)
        for x, y in [
            (14, 48),
            (26, 48),
            (15, 17),
            (25, 17),
            (15, 5),
            (25, 5),
            (5, 30),
            (35, 30),
        ]:
            stamp(x, y, [6])
    elif index == 1:
        # An outer horseshoe leads back into a flower garden from the west.
        rect(36, 14, 40, 44)
        court(37, 15, 4, 6, 3)
        rect(9, 12, 37, 18)
        court(11, 15, 7, 7, 4)
        rect(8, 14, 14, 35)
        rect(9, 30, 32, 36)
        court(27, 32, 7, 5, 3)
        block(35, 30, 35, 38)
        block(19, 37, 34, 38)
        court(37, 42, 4, 4)
        for x, y in [
            (14, 47),
            (25, 47),
            (35, 42),
            (34, 17),
            (10, 11),
            (8, 31),
            (23, 29),
            (32, 29),
        ]:
            pair(x, y)
        for x in (15, 18, 21, 24, 27, 30, 33):
            for y in (31, 35):
                stamp(x, y, [10])
        for x in (15, 18, 21, 24, 27, 30):
            for y in (13, 17):
                if x not in (21, 24):
                    stamp(x, y, [10])
    elif index == 2:
        # Three transverse metal galleries connected by narrow side lifts.
        rect(6, 51, 25, 57)
        rect(6, 36, 24, 42)
        rect(20, 42, 24, 48)
        rect(20, 45, 31, 49)
        rect(27, 33, 31, 49)
        rect(28, 32, 36, 36)
        rect(30, 20, 36, 25)
        rect(13, 19, 32, 25)
        rect(11, 8, 17, 19)
        court(19, 6, 12, 3)
        for x, y in [
            (11, 59),
            (24, 59),
            (6, 51),
            (14, 55),
            (6, 40),
            (21, 36),
            (30, 46),
            (27, 34),
            (20, 20),
            (30, 23),
            (9, 4),
            (26, 4),
        ]:
            desk(x, y)
        block(12, 37, 14, 37)
        block(12, 41, 14, 41)
    elif index == 3:
        # Nursery terraces climb east. Alternating tree groups mark the landings.
        court(27, 52, 12, 3)
        court(31, 35, 12, 3, 3)
        court(39, 23, 11, 4, 3)
        court(43, 7, 9, 4, 3)
        rect(40, 8, 46, 11)
        rect(25, 32, 35, 36)
        for x, y in [
            (20, 51),
            (24, 51),
            (32, 51),
            (23, 34),
            (30, 33),
            (38, 35),
            (30, 22),
            (39, 20),
            (45, 23),
            (36, 6),
            (48, 6),
        ]:
            pair(x, y)
            for a in (x, x + 1):
                if (a, y + 2) not in trail:
                    stamp(a, y + 2, [9])
    elif index == 4:
        # Outdoor oval followed by an island with two non-sliding ice lanes.
        court(16, 52, 9, 4)
        court(17, 39, 9, 3)
        court(23, 24, 13, 7, 5)
        block(19, 21, 27, 26)
        trail.update(steps([(23, 29), (15, 29), (15, 18), (23, 18)]))
        court(23, 6, 10, 3)
        for x, y in [
            (17, 59),
            (29, 59),
            (9, 51),
            (17, 37),
            (14, 22),
            (32, 24),
            (17, 6),
            (29, 6),
        ]:
            stamp(x, y, [5])
        for x in range(19, 28, 2):
            for y in (20, 27):
                stamp(x, y, [5])
    elif index == 5:
        # A nave framed by dragon sculptures and two broad side chapels.
        rect(6, 20, 12, 52)
        court(9, 34, 7, 4, 3)
        court(22, 9, 10, 6, 4)
        rect(23, 8, 29, 20)
        court(21, 52, 5, 3)
        for x, y in [
            (12, 56),
            (25, 56),
            (4, 32),
            (13, 32),
            (14, 6),
            (29, 6),
            (16, 10),
            (29, 11),
        ]:
            dragon(x, y)
    elif index == 6:
        # Fold around two screens, then enter the violet court from behind.
        court(25, 51, 6, 4, 3)
        court(11, 49, 5, 4)
        rect(8, 32, 14, 47)
        court(16, 31, 8, 4, 3)
        court(21, 41, 5, 3)
        rect(19, 32, 23, 40)
        court(36, 41, 4, 4)
        rect(33, 19, 39, 42)
        court(35, 18, 6, 5, 3)
        rect(23, 16, 35, 21)
        court(25, 22, 6, 4, 2)
        block(17, 27, 29, 27)
        for x, y in [
            (19, 55),
            (30, 55),
            (8, 48),
            (14, 28),
            (18, 32),
            (24, 38),
            (38, 38),
            (38, 17),
            (21, 21),
            (29, 21),
        ]:
            post(x, y)
    else:
        # Three lab stations. The first two have parallel aisles around
        # double desks. The third extends west to the professor's benches.
        court(25, 44, 10, 4)
        # The western reading room wraps two stacks. The east aisle is direct.
        court(26, 28, 9, 4)
        rect(13, 25, 21, 27)
        rect(13, 26, 16, 34)
        rect(14, 32, 22, 34)
        rect(20, 30, 30, 32)
        block(20, 28, 22, 29)
        block(17, 30, 19, 31)
        rect(21, 9, 33, 17)
        rect(6, 10, 23, 16)
        rect(4, 3, 18, 13)
        trail.update(steps([(25, 46), (21, 46), (21, 41), (25, 41)]))
        trail.update(steps([(25, 31), (29, 31), (29, 26), (25, 26)]))
        for x, y in [(18, 53), (28, 53), (23, 42), (24, 27), (27, 11)]:
            stamp(x, y, [13, 14, 13, 14], [15, 16, 15, 16], [17, 18, 17, 18])
        for x, y in [(16, 43), (31, 43), (17, 27), (30, 27), (5, 3), (14, 3)]:
            lab(x, y)
    students = []
    for x, y, facing in gates:
        dx, dy = VECTORS[facing]
        a, b = x - 3 * dx, y - 3 * dy
        # Open a full three-wide approach and cap the two ends of the line.
        for k in range(-1, 2):
            for distance in range(7):
                cells.add((a + distance * dx + k * dy, b + distance * dy + k * dx))
        for dist in (-1, 7):
            cells.discard((a + dist * dx, b + dist * dy))
        students.append((a, b, facing))
    cells = {(x, y) for x, y in cells if 1 <= x < w - 1 and 3 <= y < h - 1}
    cells.update({(c, h - 1), (c + 1, h - 1)})
    # The marked trail starts one tile behind the actual arrival point.
    assert (
        trail <= cells
        and cells.issuperset(props)
        and not (trail & (set(props) | reserved))
    ), (name, trail - cells, set(props) - cells, trail & set(props))
    return cells, trail, props, students


def check(i, walkable, students):
    name, w, h, path, gates = SPECS[i]
    start = path[0]
    blocked = {(a, b) for a, b, _ in students} | {leader(i), (w // 2 + 4, h - 3)}
    assert len(blocked) == 6 and blocked <= walkable, (
        name,
        "actors",
        blocked - walkable,
    )
    space = walkable - blocked
    route = steps(path)
    assert set(route) <= space, (name, "steps", set(route) - space)
    seen = flood(space, start)
    assert seen == space, (
        name,
        "isolated",
        len(space - seen),
        sorted(space - seen)[:8],
    )
    used = set()
    for j, (x, y, facing) in enumerate(students):
        dx, dy = VECTORS[facing]
        sight = ray(x, y, facing)
        assert sight[2] == gates[j][:2]
        assert all(
            (a + delta * dy, b + delta * dx) in space
            for a, b in sight
            for delta in [-1, 0, 1]
        ), (name, j, "approach")
        assert (x + 7 * dx, y + 7 * dy) not in walkable, (name, j, "far edge")
        assert not used.intersection(sight)
        assert set(sight) & set(route) == {sight[2]}, (name, j, "trigger")
        lx, ly = leader(i)
        approaches = {(lx + dx, ly + dy) for dx, dy in DIRECTIONS}
        assert not approaches & flood(space - set(sight), start), (name, j, "bypass")
        used.update(sight)
    return len(space)
