"""mGBA sem limite de quadros. Conferir a passagem e as duas pedras após Continue."""

from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "porto-celadon"))
from jogar import C, M, Cruise, Run, FIELD, bridge, game, digest  # noqa: E402

CASES = [
    ("patio", C, 44, 33, None),
    ("oeste", M, 8, 13, "L"),
    ("leste", M, 29, 12, "R"),
]


def run(c, ed, original, dest):
    cart, seed = game(ed)
    prev = original / cart.name
    dest.mkdir(exist_ok=True, parents=True)
    report = dict(
        rom=digest(cart.read_bytes()),
        origem=digest(prev.read_bytes()),
        bateria=digest(seed.read_bytes()),
        casos={},
    )
    for name, mid, x, y, direction in CASES:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            battery = folder / "origem.sav"
            old = Run(c, prev, seed, folder, FIELD)
            a = Cruise(old, dest)
            try:
                old.warp(divmod(mid, 256), x, y)
                c.frames(90, 0)
                a.repel(250)
                opts = c.read32(0x030052D0) + 30
                c.write8(opts, (c.read8(opts) & ~7) | 2)
                if direction:
                    a.reef(direction, name + "-antes")
                else:
                    a.record(name + "-antes")
                before = a.state()
                assert before == (mid, x, y, 1)
                a.svc.save_and_continue(battery)
            finally:
                c.stop()
            g = Run(c, cart, battery, folder, FIELD)
            t = Cruise(g, dest)
            t.saves = {}
            try:
                assert t.state() == before and g.unlocked()
                assert c.read8(c.read32(0x030052D0) + 30) & 7 == 2
                blocks = []
                if direction:
                    t.reef(direction, name)
                    blocks.append(t.state())
                    step = "D" if y == 12 else "U"
                    t.walk(step)
                    t.reef(direction, name + "-outra-fila")
                    blocks.append(t.state())
                    t.walk("D" * (15 - t.state()[2]))
                    t.walk("U" * (15 - y))
                else:
                    t.walk("URRRRLL")
                    t.record("entroncamento")
                    t.walk("D" * 11)
                    assert t.state() == (M, 14, 3, 1)
                    t.record("porto")
                    t.walk("U" * 11 + "LLD")
                    t.record(name)
                assert t.state() == before
                t.resume(name + "-continue")
                report["casos"][name] = dict(
                    inicio=before,
                    bloqueios=blocks,
                    passos=t.track,
                    volta=t.state(),
                    save_anterior=digest(battery.read_bytes()),
                    saves=t.saves,
                    telas={**a.frames, **t.frames},
                )
            finally:
                c.stop()
    (dest / "prova.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    lib, ed, original, out = sys.argv[1:]
    run(bridge(Path(lib)), ed, Path(original), Path(out) / ed)
