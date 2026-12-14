"""Inspect both edges of the repaired decorations by controller from the entrance."""

import argparse
import ctypes
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from jogar import (
    DOWN,
    LEFT,
    RIGHT,
    SPECS,
    UP,
    Run,
    capture,
    change_map,
    move_to,
    place_outside,
    warp_record,
)

# first x, row to probe, width, southernmost blocked row
CASES = {
    3: [(20, 52, 2, 53), (24, 52, 2, 53), (32, 52, 2, 53)],
    1: [(14, 48, 2, 48), (25, 48, 2, 48)],
    6: [(19, 56, 1, 57), (30, 56, 1, 57)],
}


def inspect(game, data, i, out):
    x, y, _, door, num, group = warp_record(data, 87, i)
    ex, ey, *_ = warp_record(data, group, num, door)
    place_outside(game, (group, num), ex, ey + 1)
    change_map(game, UP, (87, i))
    start = (x, y - 1)
    move_to(game, start)
    tests = []
    for a, b, width, end in CASES[i]:
        for side, direction in [(a - 1, RIGHT), (a + width, LEFT)]:
            # The guide stands one row farther north than the return lane.
            approach = (side, start[1])
            if side == x + 4:
                # Walk around the guide from the west.
                approach = (side - 1, start[1])
            move_to(game, approach)
            if approach[0] != side:
                move_to(game, (approach[0], b))
            move_to(game, (side, b))
            game.press(direction, hold=21, wait=25)
            assert game.position() == (side, b) and game.unlocked()
            capture(game.c).save(out / f"{i}-{a}-{side}.png")
            tests.append((side, b, direction))
            if i == 3 and side == 22:
                game.save_continue(out / "foto11.sav")
                assert game.position() == (22, 52)
                capture(game.c).save(out / "foto11-continue.png")
            if approach[0] != side:
                move_to(game, (approach[0], b))
            move_to(game, approach)
            move_to(game, start)
        # Also check that the roots and the first open floor are adjacent.
        if a == x + 4:
            a += 1
        move_to(game, (a, start[1]))
        move_to(game, (a, end + 1))
        game.press(UP, hold=22, wait=25)
        assert game.position() == (a, end + 1)
        tests.append((a, end + 1, UP))
        move_to(game, (a, start[1]))
        move_to(game, start)
    change_map(game, DOWN, (group, num))
    capture(game.c).save(out / f"{i}-volta.png")
    return tests


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["rom", "bridge", "battery", "out"]:
        p.add_argument(k, type=Path)
    p.add_argument("--only", type=int, nargs="+", default=list(CASES))
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    data = a.rom.read_bytes()
    for i in a.only:
        with TemporaryDirectory() as td:
            game = Run(core, a.rom.resolve(), a.battery.resolve(), Path(td), 0x081A7A31)
            try:
                tests = inspect(game, data, i, a.out)
                (a.out / f"{i}.json").write_text(
                    json.dumps(
                        {"sha256": sha256(data).hexdigest(), "contacts": tests},
                        indent=2,
                    )
                    + "\n"
                )
                print(SPECS[i][0], len(tests), flush=True)
            except Exception:
                capture(core).save(a.out / f"{i}-falha.png")
                print(game.position())
                raise
            finally:
                core.stop()


if __name__ == "__main__":
    main()
