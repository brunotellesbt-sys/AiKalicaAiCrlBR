"""Eixo de cada sala, do tapete até o lado de abordagem do líder."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gen1-4-plantas"))
from plantas import SPECS as ORIGINAL, steps, leader, VECTORS, FACING, flood, ray

# A distância entre os eixos mantém as bancadas de treino separadas.
# Os códigos 7, 8, 9 e 10 indicam norte, sul, oeste e leste no motor.
PLANS = [
    (
        [
            (20, 52),
            (20, 35),
            (12, 35),
            (12, 39),
            (6, 39),
            (6, 26),
            (27, 26),
            (27, 18),
            (20, 18),
            (20, 4),
        ],
        [(20, 44, 10), (6, 31, 9), (17, 26, 7), (24, 18, 8)],
    ),
    (
        [(21, 52), (21, 41), (38, 41), (38, 13), (9, 13), (9, 33), (29, 33)],
        [(29, 41, 7), (38, 25, 9), (22, 13, 8), (9, 23, 10)],
    ),
    (ORIGINAL[2][3], [(9, 47, 10), (17, 39, 7), (34, 28, 9), (25, 22, 8)]),
    (
        [
            (27, 56),
            (27, 42),
            (14, 42),
            (14, 32),
            (31, 32),
            (31, 21),
            (38, 21),
            (38, 4),
            (43, 4),
        ],
        [(21, 42, 7), (14, 37, 10), (24, 32, 8), (38, 13, 9)],
    ),
    (ORIGINAL[4][3], [(17, 52, 8), (12, 45, 9), (27, 29, 7), (23, 12, 10)]),
    (
        [
            (20, 62),
            (20, 52),
            (9, 52),
            (9, 21),
            (31, 21),
            (31, 11),
            (26, 11),
            (26, 3),
            (21, 3),
        ],
        [(14, 52, 7), (9, 40, 9), (9, 28, 10), (20, 21, 8)],
    ),
    (ORIGINAL[6][3], ORIGINAL[6][4]),
    (
        [
            (25, 58),
            (25, 46),
            (34, 46),
            (34, 37),
            (15, 37),
            (15, 20),
            (28, 20),
            (28, 26),
            (39, 26),
            (39, 12),
            (11, 12),
            (11, 4),
        ],
        [(25, 51, 10), (30, 37, 7), (15, 27, 9), (16, 12, 8)],
    ),
]
SPECS = [
    (label, w, h, path, eyes)
    for (label, w, h, *_), (path, eyes) in zip(ORIGINAL, PLANS, strict=True)
]


def geometry(i):
    key, w, h, turns, eyes = SPECS[i]
    route = steps(turns)
    c = w // 2
    guide = (c + 2, h - 3)
    assert route[0] == (c, h - 1) and len(route) == len(set(route))
    assert tuple(sum(t) for t in zip(route[-1], VECTORS[FACING.get(i, 7)])) == leader(i)
    assert {v for x, y, v in eyes} == set(VECTORS)
    students = []
    space = set(route) | {leader(i), guide, (c + 1, h - 3), (c + 1, h - 1)}
    for x, y, f in eyes:
        dx, dy = VECTORS[f]
        a, b = x - 3 * dx, y - 3 * dy
        band = set(ray(a, b, f)) | {(a, b)}
        assert band & space == {(x, y)}, (key, band & space)
        students.append((a, b, f))
        space.update(band)
    check(i, space, students)
    return space, route, students


def check(i, space, students):
    key, w, h, turns, eyes = SPECS[i]
    path = steps(turns)
    assert set(path) <= space and all(0 < x < w - 1 and 1 <= y < h for x, y in space)
    assert flood(space, path[0]) == space
    # Uma árvore conectada tem exatamente um caminho simples entre dois pontos.
    edges = sum((x + 1, y) in space for x, y in space) + sum(
        (x, y + 1) in space for x, y in space
    )
    assert edges == len(space) - 1, (key, edges, len(space))
    assert len(students) == 4
    for (a, b, f), (x, y, face) in zip(students, eyes, strict=True):
        sight = set(ray(a, b, f))
        assert f == face and sight <= space and sight & set(path) == {(x, y)}
        assert leader(i) not in flood(space - sight, path[0])
    assert [p for p in path if p in {e[:2] for e in eyes}] == [e[:2] for e in eyes]


if __name__ == "__main__":
    for i in range(8):
        area, route, students = geometry(i)
        print(i, len(area), len(route), students)
