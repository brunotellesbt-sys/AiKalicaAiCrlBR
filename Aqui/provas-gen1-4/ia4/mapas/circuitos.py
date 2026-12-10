"""Traverse the Lost Cave's directional puzzle and return to its entrance on foot."""

import argparse
from registro import write_records
from collections import deque
import ctypes
import hashlib
from pathlib import Path
import tempfile

from portas import Cart, DIRS, ROOT, ROMS, Run, field_ready, place_outside

from batalha import finish_battle

ENTRANCE = (36, 12)


def shortest(start, done, neighbours):
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        point, path = queue.popleft()
        if done(point):
            return path
        for other, instruction in neighbours(point):
            if other not in seen:
                seen.add(other)
                queue.append((other, path + [instruction]))
    return None


def itinerary(cart, location, goal):
    def neighbours(room):
        for warp in cart.room(room)[3]:
            next_room = (warp[5], warp[4])
            if next_room[0] == 36 and 12 <= next_room[1] <= 26:
                yield next_room, (next_room, warp)

    return shortest(location, lambda r: r == goal, neighbours)


def approach(cart, room, start, warp, blocked):
    desc = cart.room(room)
    doors = {w[:2] for w in desc[3]}
    # Approach passages from the centre. This also works for the entrance ladder.
    wx, wy = warp[:2]
    choices = []
    for dx, dy, button in DIRS:
        target = wx - dx, wy - dy
        if not cart.walkable(desc, *target) or target in doors or target in blocked:
            continue

        def neighbours(p):
            for ax, ay, key in DIRS:
                q = p[0] + ax, p[1] + ay
                if q not in doors and q not in blocked and cart.walkable(desc, *q):
                    yield q, (key, q)

        path = shortest(start, lambda p: p == target, neighbours)
        if path is not None:
            choices.append(
                (abs(target[0] - 5) + abs(target[1] - 5), len(path), path, button)
            )
    assert choices, (room, start, warp)
    return min(choices)[2:]


def walk_step(run, key, target):
    for _ in range(3):
        run.press(key, hold=11, wait=20)
        if not run.unlocked():
            finish_battle(run)
        if run.position() == target:
            return True
    return False


def use_door(run, cart, room, warp):
    blocked = set()
    for _ in range(100):
        start = run.position()
        path, key = approach(cart, room, start, warp, blocked)
        if not path:
            break
        button, target = path[0]
        if not walk_step(run, button, target):
            blocked.add(target)
        assert run.location() == room
    else:
        raise AssertionError(("Approach did not terminate", room, warp))
    for _ in range(4):
        run.press(key, hold=11, wait=180)
        if run.location() != room:
            return
        if not run.unlocked():
            finish_battle(run)
    raise AssertionError(("Door did not open", room, warp, run.position()))


def dotted_hole(run, cart):
    start = (35, 115)
    place_outside(run, start, 6, 6)
    run.c.write8(0x0203BD5C, 1)
    log = []
    for n in (116, 117, 118, 119, 120, 115):
        room = run.location()
        warp = next(w for w in cart.room(room)[3] if w[4:] == (n, 35))
        use_door(run, cart, room, warp)
        assert run.location() == (35, n) and field_ready(run), (
            "Dotted Hole",
            room,
            n,
            run.location(),
        )
        log.append(
            dict(de=room, porta=warp[:2], para=run.location(), chegada=run.position())
        )
    assert run.location() == start
    return log


def traverse(run, cart):
    place_outside(run, ENTRANCE, 5, 6)
    # Isolate layout traversal from random encounters on the disposable run.
    run.c.write8(0x0203BD5C, 1)
    log = []
    visited = {ENTRANCE}
    # Visit the four item rooms before following Selphy back to Resort Gorgeous.
    for n in (23, 24, 25, 26, 22):
        for dest, warp in itinerary(cart, run.location(), (36, n)):
            room = run.location()
            use_door(run, cart, room, warp)
            assert run.location() == dest, (
                "Door",
                room,
                warp,
                run.position(),
                run.location(),
            )
            arrival = run.position()
            if not field_ready(run):
                finish_battle(run)
            visited.add(dest)
            log.append(dict(de=room, porta=warp[:2], para=dest, chegada=arrival))
            if dest == (36, 22):
                # Selphy sends the player back to Resort Gorgeous after her battle.
                assert run.location() == (37, 50) and run.unlocked(), (
                    run.location(),
                    run.position(),
                )
                log.append(
                    dict(
                        de=dest,
                        evento="Selphy",
                        para=run.location(),
                        chegada=run.position(),
                    )
                )
            else:
                assert run.location() == dest and run.unlocked()
    assert run.location() == (37, 50) and visited == {(36, n) for n in range(12, 27)}
    return log


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--circuit", choices=("lost", "dotted"), default="lost")
    a = p.parse_args()
    data = a.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == ROMS[a.edition]
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    c = ctypes.CDLL(str(a.bridge.resolve()))
    with tempfile.TemporaryDirectory() as td:
        run = Run(c, a.rom.resolve(), battery, Path(td), 0x081A7A31)
        try:
            run.initial_party = bytes(run.c.read8(0x020365CC + i) for i in range(600))
            log = (traverse if a.circuit == "lost" else dotted_hole)(run, Cart(data))
        finally:
            c.stop()
    write_records(a.output, a.edition, sha, "trechos", log)


if __name__ == "__main__":
    main()
