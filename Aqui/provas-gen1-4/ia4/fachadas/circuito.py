"""Approach the 18 doors via Surf, walk around each mountain and return to sea."""

import json
import tempfile
from collections import deque
from hashlib import sha256
from pathlib import Path

# isort: off
from vistas import caves, place, play, screen, settings, terrain
from fachadas import COMPACT, WIDE, FACES, header, mountain, pointer
from teste import at, mount, paddle, transfer
# isort: on

DIRS = {"left": (-1, 0), "up": (0, -1), "right": (1, 0), "down": (0, 1)}


def loaded(run, data, room):
    w, _h, blocks, _, _ = terrain(data, room)
    core = run.c
    assert core.read32(0x02001AA0) == pointer(data, header(data, room)) + 0x8000000
    stride = core.read32(0x03002610)
    grid = core.read32(0x03002618)
    assert stride == w + 15
    for (x, y), expected in blocks.items():
        actual = core.read16(grid + 2 * ((y + 7) * stride + x + 7))
        assert actual == expected, (room, x, y, hex(actual), hex(expected))
    return len(blocks)


def audit(before, after, room, n):
    w, h, g, _, door = terrain(after, room)
    a, b, original, _, previous = terrain(before, room)
    assert (a, b, previous) == (w, h, door)
    assert all(g[p] == t for p, t in original.items() if t >> 12 == 1 or t == 0x30A9)
    assert all(
        g[p] >> 12 == 3 and not g[p] & 0xC00
        for p, t in original.items()
        if t >> 12 == 3
    )
    assert mountain(g) <= mountain(original)
    assert all(
        (g[x + i, y + j] >> 12) != 1
        for x, y in mountain(g)
        for i in range(-2, 3)
        for j in range(-2, 3)
    )
    assert (mountain(g) == mountain(original)) == (n in FACES)
    for y in {b for _, b in mountain(g)}:
        row = sorted(x for x, b in mountain(g) if b == y)
        assert row == list(range(row[0], row[-1] + 1))
        assert (g[row[0], y], g[row[-1], y]) in {
            (0x498, 0x49A),
            (0x4A0, 0x4A2),
            (0x4A8, 0x4AA),
        }
    dry = {p for p, t in g.items() if t >> 12 == 3 and p != door[:2]}
    seen = set()
    queue = deque([next(iter(dry))])
    while queue:
        point = queue.popleft()
        if point in seen or point not in dry:
            continue
        seen.add(point)
        x, y = point
        queue.extend((x + i, y + j) for i, j in DIRS.values())
    assert seen == dry, (room, dry - seen)
    return len(dry)


def walk(run, room, g, side, n):
    x, y = run.position()
    dx, dy = DIRS[side]
    for _ in range(n):
        x += dx
        y += dy
        assert g[x, y] >> 12 == 3 and g[x, y] != 0x30A9, (room, x, y)
        paddle(run, side, 1)
        at(run, room, (x, y))


def circuit(run, data, n, room, out):
    _w, h, g, _, door = terrain(data, room)
    x, y, _, _, other, group = door
    inside = group, other
    # On Cave08 two reef cells sit directly below the door.
    coast = x + (n == 8)
    water = next(j for j in range(y + 1, h) if g[coast, j] >> 12 == 1)
    assert g[coast, water] == 0x112B
    place(run, room, (coast, water))
    at(run, room, (coast, water), True)
    paddle(run, "up", 1)
    run.c.frames(100, 0)
    at(run, room, (coast, water - 1))
    walk(run, room, g, "up", water - y - 2)
    if coast != x:
        walk(run, room, g, "left", 1)
    at(run, room, (x, y + 1))
    top = 6 if n in COMPACT else 7 if n in WIDE else 9
    side = 5 if n in COMPACT else 6
    # Stay inside the dry outline near the two sloping corners.
    for direction, count, label in [
        ("left", side, None),
        ("up", top, None),
        ("right", side - 4, None),
        ("up", 1, "noroeste"),
        ("right", 4, "norte"),
        ("right", 4, "nordeste"),
        ("down", 1, None),
        ("right", side - 4, None),
        ("down", top, None),
        ("left", side, None),
    ]:
        walk(run, room, g, direction, count)
        if label:
            screen(run.c).save(out / f"{n:02}-{label}.png")
    at(run, room, (x, y + 1))
    run.press(64, hold=1, wait=16)
    screen(run.c).save(out / f"{n:02}-frente.png")
    transfer(run, 64, inside)
    assert run.unlocked()
    interior = run.position()
    screen(run.c).save(out / f"{n:02}-dentro.png")
    if n == 4:
        run.walk("down", 1)
        transfer(run, 64, room)
    elif n in COMPACT:
        run.walk("left", 1)
        transfer(run, 16, room)
    else:
        transfer(run, 128, room)
    at(run, room, (x, y + 1))
    if coast != x:
        walk(run, room, g, "right", 1)
    walk(run, room, g, "down", water - y - 2)
    mount(run, "down")
    at(run, room, (coast, water), True)
    screen(run.c).save(out / f"{n:02}-surf.png")
    return {
        "door": door,
        "inside": inside,
        "entry": interior,
        "steps": 4 * side + 2 * (top + 1),
        "surf": (coast, water),
    }


def main():
    a = settings()
    data = a.rom.read_bytes()
    before = a.old.read_bytes()
    with tempfile.TemporaryDirectory() as td:
        for n, room in sorted(caves().items()):
            if a.only and n not in a.only:
                continue
            count = audit(before, data, room, n)
            with play(a.core, a.rom, a.save, Path(td)) as run:
                try:
                    report = circuit(run, data, n, room, a.out)
                except Exception as exc:
                    print(
                        n,
                        "failed",
                        run.location(),
                        run.position(),
                        repr(exc),
                        flush=True,
                    )
                    screen(run.c).save(a.out / f"{n:02}-falha.png")
                    raise
            report.update(
                rom_sha256=sha256(data).hexdigest(),
                island=n,
                map=room,
                connected_sand=count,
            )
            (a.out / f"{n:02}-trajeto.json").write_text(
                json.dumps(report, indent=2) + "\n"
            )
            print(n, room, "ok", flush=True)


if __name__ == "__main__":
    main()
