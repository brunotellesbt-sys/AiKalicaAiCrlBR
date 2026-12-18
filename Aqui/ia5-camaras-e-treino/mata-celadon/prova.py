"""Retomar baterias do #286 e percorrer no mGBA a faixa que exibia água."""

from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "porto-celadon"))
from jogar import C, M, Cruise, Run, FIELD, bridge, game, digest  # noqa: E402

CASES = [
    ("sul", 25, 37, "D", "R" * 21 + "DDDD", "UUUU" + "L" * 21),
    ("canto", 4, 37, "L", "R" * 21, "L" * 21),
    ("oeste", 4, 31, "L", "RR", "LL"),
    ("noroeste", 4, 2, "L", "D", "U"),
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
    for name, x, y, direction, out, back in CASES:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            battery = folder / "origem.sav"
            old = Run(c, prev, seed, folder, FIELD)
            a = Cruise(old, dest)
            try:
                old.warp((37, 6), x, y)
                c.frames(90, 0)
                a.repel(250)
                opts = c.read32(0x030052D0) + 30
                c.write8(opts, (c.read8(opts) & ~7) | 2)
                before = a.state()
                assert before == (C, x, y, 1)
                a.reef(direction, name + "-antes")
                a.svc.save_and_continue(battery)
            finally:
                c.stop()
            g = Run(c, cart, battery, folder, FIELD)
            t = Cruise(g, dest)
            t.saves = {}
            try:
                assert t.state() == before and g.unlocked()
                assert c.read8(c.read32(0x030052D0) + 30) & 7 == 2
                assert c.read32(0x02001AA0) == 0x0937ED7C
                t.reef(direction, name)
                for phase in (1, 2):
                    c.frames(17, 0)
                    t.shot(f"{name}-fase{phase}")
                if name == "canto":
                    t.reef("D", "canto-sul")
                if name == "noroeste":
                    t.reef("U", "noroeste-norte")
                t.walk(out)
                end = t.state()
                if name == "sul":
                    assert end == (M, 14, 1, 1)
                    t.record("divisa")
                t.walk(back)
                assert t.state() == before and c.read32(0x02001AA0) == 0x0937ED7C
                t.resume(name + "-continue")
                report["casos"][name] = dict(
                    inicio=before,
                    barreira=direction,
                    ida=end,
                    passos=t.track,
                    volta=t.state(),
                    save_anterior=digest(battery.read_bytes()),
                    saves=t.saves,
                    telas={**a.frames, **t.frames},
                )
            except Exception:
                print("Posição", t.state(), t.track[-2:], flush=True)
                t.shot("erro")
                raise
            finally:
                c.stop()
    (dest / "prova.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    lib, ed, original, out = sys.argv[1:]
    run(bridge(Path(lib)), ed, Path(original), Path(out) / ed)
