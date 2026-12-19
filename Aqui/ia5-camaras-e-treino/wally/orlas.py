"""Reproduzir as câmeras do cais de Seven e da praia vista do canal 96.8."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from desafios import FIELD, Run, bridge, fast, game, screen


def check(c, edition, dest):
    cart, seed = game(edition)
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        try:
            fast(c)
            for loc, x, y, name, key, goal in [
                ((37, 59), 15, 10, "sevault", 32, (14, 10)),
                ((37, 59), 11, 13, "escada", 128, (11, 14)),
                ((37, 59), 17, 8, "barco", 16, (18, 8)),
                ((96, 8), 5, 4, "praia", 64, (5, 3)),
            ]:
                g.warp(loc, x, y)
                c.frames(100, 0)
                if name != "escada":
                    screen(c).save(dest / (name + ".png"))
                mode = c.read8(0x02001560) & 31
                assert mode == (1 if name in ("escada", "sevault") else 8), (name, mode)
                g.press(key, 7, 75)
                if g.position() == (x, y):
                    g.press(key, 7, 75)
                assert g.position() == goal and g.location() == loc, (
                    edition,
                    name,
                    g.position(),
                )
                assert c.read8(0x02001560) & 31 == mode
        finally:
            c.stop()


if __name__ == "__main__":
    check(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]))
