"""Load real batteries saved on the superseded layouts. Check live tiles and progress."""

import argparse
import ctypes
import json
import struct
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from jogar import SPECS, Run, capture, layout, move_to, place_outside, prepare_rematch
from montar_plantas import room

# Walkable spots on old marked paths which are no longer floors.
OLD = [
    (10, 39),
    (7, 24),
    (29, 16),
    (17, 30),
    (37, 28),
    (33, 31),
    (31, 10),
    (35, 32),
    (22, 52),
]


def progress(game):
    return {
        "gyms": [i for i in range(0x1000, 0x1050) if game.flag(i)],
        "story": [game.var(v) for v in (0x405F, 0x4083)],
        "party": sha256(
            bytes(game.c.read8(0x020365CC + j) for j in range(600))
        ).hexdigest(),
    }


def loaded(core, data, i):
    _, w, h, *_ = SPECS[i]
    off = room(data, i)[0]
    stride = core.read32(0x03002610)
    grid = core.read32(0x03002618)
    assert stride == w + 15
    for y in range(h):
        for x in range(w):
            actual = core.read16(grid + 2 * ((y + 7) * stride + x + 7))
            expected = struct.unpack_from("<H", data, off + 2 * (y * w + x))[0]
            assert actual == expected, (x, y, hex(actual), hex(expected))
    return w * h


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ["parent", "rom", "bridge", "battery", "out"]:
        p.add_argument(k, type=Path)
    p.add_argument("--only", nargs="+", type=int, default=[8, 3, 1, 0, 2, 4, 5, 6, 7])
    a = p.parse_args()
    out = a.out
    out.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    new = a.rom.read_bytes()
    old = a.parent.read_bytes()
    for case in a.only:
        i = case if case < 8 else 3
        coord = OLD[case]
        key, w, h, *_ = SPECS[i]
        cells, _, props, _ = layout(i)
        assert (coord in cells - set(props)) == (case == 8)
        source = room(old, i)[0]
        assert not (
            struct.unpack_from("<H", old, source + 2 * (coord[1] * w + coord[0]))[0]
            & 0xC00
        )
        save = out / f"{case}-antigo.sav"
        with TemporaryDirectory() as td:
            game = Run(
                core, a.parent.resolve(), a.battery.resolve(), Path(td), 0x081A7A31
            )
            try:
                if case < 8:
                    prepare_rematch(game, i)
                    # Also exercise partial trainer progress on the disposable copy.
                    f = 0x1009 + 4 * i
                    addr = core.read32(0x030052CC) + 0x1E30 + f // 8
                    core.write8(addr, core.read8(addr) | 1 << (f % 8))
                place_outside(game, (87, i), *coord)
                game.save_continue(save)
                assert game.position() == coord and game.location() == (87, i)
                state = progress(game)
                capture(core).save(out / f"{case}-antes.png")
            finally:
                core.stop()
            game = Run(core, a.rom.resolve(), save, Path(td), 0x081A7A31)
            try:
                landing = (w // 2, h - 3)
                assert game.location() == (87, i) and game.position() == landing
                assert {2, 255} <= set(game.visible()), game.visible()
                assert progress(game) == state, (progress(game), state)
                count = loaded(core, new, i)
                capture(core).save(out / f"{case}-depois.png")
                next_step = w // 2, h - 4
                assert move_to(game, next_step) == 1
                game.save_continue(out / f"{case}-novo.sav")
                assert game.position() == next_step and game.location() == (87, i)
                assert progress(game) == state
                loaded(core, new, i)
                capture(core).save(out / f"{case}-continue.png")
                report = {
                    "room": [87, i],
                    "old": coord,
                    "landing": landing,
                    "next": next_step,
                    "old_sha256": sha256(old).hexdigest(),
                    "sha256": sha256(new).hexdigest(),
                    "cells": count,
                    "progress": state,
                }
                (out / f"{case}.json").write_text(json.dumps(report, indent=2) + "\n")
                print(key, coord, landing, count, flush=True)
            finally:
                core.stop()


if __name__ == "__main__":
    main()
