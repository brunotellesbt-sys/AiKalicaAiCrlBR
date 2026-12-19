"""Do corredor horizontal até a ilha e de volta, com a câmera de cada mapa."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys, json
from hashlib import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sem-bases"))
from prova import bridge, game, Run, FIELD, fast, SYM, capture_atlas
from divisas_248 import Trip

A, B, C = 0x5D5D, 0x5E10, 0x5E1C
BORDERS = {
    (A, 17, 31, "D"): (B, 9, 0),
    (B, 9, 6, "D"): (C, 11, 0),
    (C, 11, 0, "U"): (B, 9, 6),
    (B, 9, 0, "U"): (A, 17, 31),
}


def visit(c, ed, dest):
    dest.mkdir(exist_ok=True, parents=True)
    cart, seed = game(ed)
    with TemporaryDirectory() as folder:
        g = Run(c, cart, seed, Path(folder), FIELD)
        t = Trip(g, dest)

        def atlas(label):
            def picture(tag):
                t.shot(label + "-" + tag)

            capture_atlas(
                dict(
                    lib=c,
                    s=SYM,
                    press=lambda k: g.press(k, 2, 40),
                    step=lambda n: c.frames(n, 0),
                    picture=picture,
                )
            )
            g.press(2, wait=200)
            g.press(2, wait=90)
            assert g.unlocked()

        def walk(path):
            for k in path:
                t.move(k, border=BORDERS.get((*t.state()[:3], k)))
                assert t.state()[3] == 8, t.state()

        try:
            fast(c)
            g.warp((93, 93), 10, 20)
            t.repel(500)
            c.frames(90, 0)
            start = t.state()
            walk("R" * 7)
            t.shot("entrada")
            walk("D" * 15)
            assert t.state() == (B, 9, 3, 8)
            atlas("costa")
            sha = t.svc.save_and_continue(Path(folder) / "canal.sav")
            assert t.state() == (B, 9, 3, 8) and g.unlocked(), t.state()
            t.shot("continue")
            walk("D" * 12)
            assert t.state() == (C, 11, 8, 8)
            t.shot("enseada")
            walk("U" * 27 + "L" * 7)
            assert t.state() == start
            g.warp((0, 15), 10, 19)
            c.frames(95, 0)
            atlas("pacifidlog")
            data = dict(
                rom=sha256(cart.read_bytes()).hexdigest(),
                inicio=start,
                retomada=dict(estado=(B, 9, 3, 8), sha256=sha),
                passos=t.track,
                telas=t.frames,
            )
            (dest / "trajeto.json").write_text(
                json.dumps(data, ensure_ascii=False) + "\n"
            )
        finally:
            c.stop()


if __name__ == "__main__":
    visit(bridge(Path(sys.argv[1])), sys.argv[2], Path(sys.argv[3]))
