"""Salvar no par anterior, carregar o mesmo cartucho de bateria na versão do canal e andar."""

import json, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from jogar import C, V, M, Cruise, Run, FIELD, bridge, game, digest


def run(c, ed, original, dest):
    cart, seed = game(ed)
    dest.mkdir(exist_ok=True, parents=True)
    tests = [
        ("praca", C, 46, 36, 46, 36, "DDDD", (M, 14, 0, 1)),
        ("passagem", V, 2, 20, 2, 20, "LLL", (M, 51, 60, 8)),
        ("recife-oeste", V, 0, 7, 1, 7, "R", (V, 2, 7, 8)),
        ("recife-norte", V, 5, 0, 5, 1, "D", (V, 5, 2, 8)),
        ("recife-leste", V, 47, 33, 46, 33, "L", (V, 45, 33, 8)),
    ]
    log = {}
    for name, mid, x, y, nx, ny, path, end in tests:
        with TemporaryDirectory() as tmp:
            old = Run(c, original / cart.name, seed, Path(tmp), FIELD)
            a = Cruise(old, dest)
            save = dest / (name + ".sav")
            try:
                old.warp(divmod(mid, 256), x, y)
                a.repel(250)
                a.record(name + "-antes")
                before = a.state()
                a.svc.save_and_continue(save)
            finally:
                c.stop()
            g = Run(c, cart, save, Path(tmp), FIELD)
            trip = Cruise(g, dest)
            try:
                trip.record(name + "-depois")
                assert trip.state() == (mid, nx, ny, before[3]), (trip.state(), before)
                trip.walk(path)
                assert trip.state() == end
                log[name] = dict(
                    antes=before, save=digest(save.read_bytes()), movimento=trip.track, final=end
                )
            finally:
                c.stop()
    (dest / "antigos.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    lib, ed, original, out = sys.argv[1:]
    run(bridge(Path(lib)), ed, Path(original), Path(out) / ed / "antigos")
