"""Take native map mosaics and gameplay frames in both editions."""

import argparse
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "ginasios"))
from percorrer import GEOMETRY, capture, place_outside, plan, warp_record
from revisao import Cart, Run


def shot(game, room, x, y):
    place_outside(game, room, x, y)
    game.c.frames(40, 0)
    return capture(game.c)


def full(game, room, w, h):
    panel = Image.new("RGB", (16 * w, 16 * h))
    for y in range(0, h, 8):
        for x in range(0, w, 12):
            u = min(w - 1, x + 6)
            v = min(h - 1, y + 4)
            left, top = 112 + 16 * (x - u), 72 + 16 * (y - v)
            frame = shot(game, room, u, v).crop((left, top, left + 192, top + 128))
            frame.paste(
                shot(game, room, u - 3, v).crop((152, 48, 184, 104)),
                (104 - left, 48 - top),
            )
            panel.paste(frame, (x * 16, y * 16))
    return panel


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ed", choices=("Normal", "Hard"))
    for k in ["rom", "bridge", "save", "out"]:
        p.add_argument(k, type=Path)
    p.add_argument("--only", nargs="+", type=int, default=[3, 1, 0, 2, 4, 5, 6, 7])
    p.add_argument("--outside", action="store_true")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    data = a.rom.read_bytes()
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    cart = Cart(data)
    with TemporaryDirectory() as tmp:
        r = Run(core, a.rom.resolve(), a.save.resolve(), Path(tmp), 0x081A7A31)
        try:
            # Camera passes only. Do not start a battle on a camera anchor.
            for flag in range(0x1009, 0x1029):
                addr = core.read32(0x030052CC) + 0x1E30 + flag // 8
                core.write8(addr, core.read8(addr) | (1 << (flag % 8)))
            for i in a.only:
                name = list(GEOMETRY)[i]
                room = (87, i)
                w, h, *_ = cart.room(room)
                if i == 3:
                    shot(r, room, 22, 52).save(a.out / "11.png")
                x, y, _, warp, num, grp = warp_record(data, 87, i)
                exterior = (grp, num)
                ex, ey = warp_record(data, grp, num, warp)[:2]
                if a.outside:
                    place_outside(
                        r,
                        exterior,
                        ex - 1 if i == 7 else ex,
                        ey if i == 7 else ey + 1,
                        dialogue=i == 4,
                    )
                    capture(core).save(a.out / f"{i}-porta.png")
                shot(r, room, x, y - 1).save(a.out / f"{i}-entrada.png")
                lx, ly = plan(name)["leader"]
                ay = ly + 2 if cart.walkable(cart.room(room), lx, ly + 2) else ly - 2
                assert cart.walkable(cart.room(room), lx, ay)
                shot(r, room, lx, ay).save(a.out / f"{i}-arena.png")
                full(r, room, w, h).save(a.out / f"{i}-mapa.png")
                print(a.ed, i, name, flush=True)
        finally:
            core.stop()
    (a.out / "rom.json").write_text(
        json.dumps({"sha256": sha256(data).hexdigest(), "ids": a.only})
    )


if __name__ == "__main__":
    main()
