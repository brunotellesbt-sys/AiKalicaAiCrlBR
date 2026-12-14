"""Test the outermost usable sightline tile and its adjacent blind spot."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys
import tempfile

from percorrer import (
    GEOMETRY,
    ROOT,
    ROMS,
    Run,
    finish_battle,
    place_outside,
    plan,
    prepare_rematch,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mapas"))
from portas import Cart, DIRS

FACING = {"LEFT": (-1, 0), "RIGHT": (1, 0), "UP": (0, -1), "DOWN": (0, 1)}


def probe(run, cart, index, key, *, students=None):
    room = (87, index)
    desc = cart.room(room)
    prepare_rematch(run, index)
    results = []
    if students is None:
        students = plan(key)["students"]
    for j, student in enumerate(students):
        x, y = student["position"]
        dx, dy = FACING[student["facing"]]
        distance = student["sight"]
        end = (x + distance * dx, y + distance * dy)
        beyond = end[0] + dx, end[1] + dy
        assert cart.walkable(desc, *end) and not cart.walkable(desc, *beyond)
        # All six ray tiles must be clear. The seventh is a wall on these layouts.
        assert all(
            cart.walkable(desc, x + i * dx, y + i * dy) for i in range(1, distance + 1)
        )
        side = (end[0] + dy, end[1] - dx)
        assert cart.walkable(desc, *side)
        place_outside(run, room, *side)
        run.c.frames(150, 0)
        assert run.unlocked() and run.position() == side
        button = next(k for ax, ay, k in DIRS if (ax, ay) == (-dy, dx))
        for _ in range(3):
            run.press(button, hold=11, wait=30)
            if run.position() == end:
                break
        assert run.position() == end and not run.unlocked(), (
            key,
            j,
            end,
            run.position(),
        )
        tid = 1769 + 4 * index + j
        finish_battle(run, tid)
        results.append(
            dict(
                trainer=tid,
                blind_spot=side,
                detected_at=end,
                distance=distance,
                wall_beyond=beyond,
            )
        )
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=ROMS)
    p.add_argument("rom", type=Path)
    p.add_argument("bridge", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    data = a.rom.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == ROMS[a.edition]
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.edition.lower() + "-24-insignias.sav")
    )
    core = ctypes.CDLL(str(a.bridge.resolve()))
    cart = Cart(data)
    gyms = {}
    for i, key in enumerate(GEOMETRY):
        with tempfile.TemporaryDirectory() as td:
            run = Run(core, a.rom.resolve(), battery, Path(td), 0x081A7A31)
            try:
                run.initial_party = bytes(
                    core.read8(0x020365CC + i) for i in range(600)
                )
                gyms[key] = probe(run, cart, i, key)
                print(a.edition, key, len(gyms[key]), flush=True)
            finally:
                core.stop()
    a.output.write_text(
        json.dumps(dict(edition=a.edition, rom_sha256=sha, gyms=gyms), indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
