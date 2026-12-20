"""Verificar janelas, zoom e a divisa interna de uma rota no mGBA."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from runpy import run_path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sem-bases"))
from prova import Run, bridge, game, FIELD, fast, SYM, capture_atlas
from divisas_248 import Trip

encoded = run_path(str(HERE.parents[2] / "mods/hoenn/gen1-4-rotas-surf/montar.py"))[
    "encoded"
]


def visit(c, ed, dest):
    dest.mkdir(parents=True, exist_ok=True)
    cart, seed = game(ed)
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, seed, Path(tmp), FIELD)
        t = Trip(g, dest)
        notices = []
        shown = {}

        def start(k, x, y):
            g.warp(k, x, y)
            t.repel(400)
            c.frames(240, 0)

        def window(tag):
            active = any(
                c.read32(0x03006D3C + i * 40) == 0x0818FC11
                and c.read8(0x03006D40 + i * 40)
                for i in range(16)
            )
            notices.append([tag, *t.state(), active])
            assert bool(active) == (tag != "mesma-rota-38"), (tag, t.state(), active)
            c.frames(36, 0)
            t.shot(tag)
            c.frames(220, 0)

        def atlas(tag):
            def picture(scale):
                ptr = c.read32(SYM["sJourneyWorldMap"])
                sel = c.read16(ptr + 0x806)
                addr = c.read32(0x084E24C8 + 12 * sel + 8)
                number = {"canal": 26, "petalburg": 38, "three": 56}[tag]
                name = f"ROUTE {number}"
                assert bytes(c.read8(addr + i) for i in range(9)) == encoded(name), (
                    tag,
                    sel,
                    hex(addr),
                )
                shown[tag + "-" + scale] = [
                    c.read8(ptr + 0x808),
                    c.read8(ptr + 0x809),
                    sel,
                    name,
                ]
                t.shot(tag + "-" + scale)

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

        try:
            fast(c)
            start((37, 6), 46, 39)
            t.move("D", border=(0x6009, 14, 0))
            window("entrada-26")
            for key in "DDRRR":
                t.move(key)
            g.press(16, 2, 22)
            g.press(1, wait=120)
            assert not g.unlocked()
            t.shot("placa")
            g.press(2, wait=70)
            atlas("canal")
            start((93, 93), 17, 31)
            t.move("D", border=(0x5E10, 9, 0))
            window("mesma-rota-38")
            atlas("petalburg")
            start((37, 49), 13, 26)
            t.move("D", border=(0x5A42, 3, 0))
            window("entrada-56")
            atlas("three")
            (dest / "visita.json").write_text(
                json.dumps(
                    dict(
                        rom=sha256(cart.read_bytes()).hexdigest(),
                        passos=t.track,
                        avisos=notices,
                        atlas=shown,
                        telas=t.frames,
                    ),
                    indent=2,
                )
                + "\n"
            )
        finally:
            c.stop()


if __name__ == "__main__":
    for edition in sys.argv[3:] or ("Normal", "Hard"):
        visit(bridge(Path(sys.argv[1])), edition, Path(sys.argv[2]) / edition)
