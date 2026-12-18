"""Amostra de ida e volta sem gravação. Usar as duas ROMs finais."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import json

from prova import Cruise, Run, FIELD, bridge, digest, fast, game, trial


def passage(c, ed, folder):
    cart, seed = game(ed)
    dest = folder / ed
    dest.mkdir(parents=True, exist_ok=True)
    log = {"rom": digest(cart.read_bytes()), "atlas": trial(c, cart, seed, dest, False)}
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Cruise(g, dest)
        try:
            fast(c)
            for name, mid, x, y in [
                ("rota1", (37, 19), 5, 4),
                ("rota101", (0, 16), 4, 6),
                ("meteor", (24, 0), 6, 28),
            ]:
                g.warp(mid, x, y)
                c.frames(70, 0)
                t.repel(250)
                start = t.state()
                t.walk("D")
                t.record(name)
                t.walk("DUU")
                assert t.state() == start
            log.update(telas=t.frames, passos=t.track)
        finally:
            c.stop()
    (dest / "passos.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    passage(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]))
