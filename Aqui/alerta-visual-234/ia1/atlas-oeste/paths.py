from collections import deque

segs = [
    (
        (94, 2, 20, 4),
        [
            (95, 85, 3, 4),
            (93, 60, 2, 4),
            (95, 91, 4, 4),
            (93, 93, 28, 20),
            (94, 16, 20, 4),
            (94, 28, 22, 4),
            (94, 30, 20, 3),
            (94, 28, 20, 5),
            (94, 28, 12, 18),
            (94, 28, 20, 18),
            (94, 73, 4, 0),
            (94, 79, 3, 4),
            (95, 98, 11, 4),
            (94, 80, 11, 3),
            (94, 55, 11, 10),
        ],
    ),
    ((93, 79, 1, 16), [(93, 79, 11, 16), (93, 79, 11, 10)]),
    ((93, 9, 21, 8), [(93, 9, 20, 28), (93, 9, 21, 42)]),
]


def path(coast, start, end):
    queue = deque([(start, "")])
    seen = {start}
    while queue:
        pos, line = queue.popleft()
        if pos == end:
            return line
        for d in "RLDU":
            nxt = coast.adjacent(pos, d)
            if (
                not nxt
                or nxt in seen
                or nxt[:2] not in allowed
                or nxt in forbidden
                or coast.word(nxt) & 0xFC00 != 0x1000
            ):
                continue
            seen.add(nxt)
            queue.append((nxt, line + d))
    raise ValueError(start, end)


allowed = {p[:2] for start, points in segs for p in [start, *points]} | {(94, 29)}
forbidden = {
    (93, 60, 4, 2),
    (93, 60, 4, 3),
    (93, 60, 4, 4),
    (93, 60, 4, 5),
    (94, 30, 16, 2),
    (94, 30, 16, 3),
    (94, 30, 16, 4),
    (94, 28, 9, 21),
    (94, 30, 16, 5),
}
