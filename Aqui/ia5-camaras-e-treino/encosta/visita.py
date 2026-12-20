"""Reproduzir o enquadramento do barco e acompanhar a curva da montanha."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "sem-bases"))
from prova import Run, bridge, FIELD, game, fast
from divisas_248 import Trip
from gen1_4_downloads import rom_at_layer


def visit(c, ed, out):
    dest = out / ed
    dest.mkdir(parents=True, exist_ok=True)
    _, seed = game(ed)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        cart = folder / "porto.gba"
        for stage in ("gen1-4-praias-ilhotas", "gen1-4-encosta"):
            cart.write_bytes(rom_at_layer(ROOT, ed, stage))
            g = Run(c, cart, seed, folder, FIELD)
            t = Trip(g, dest)
            try:
                fast(c)
                original = stage.endswith("ilhotas")
                if original:
                    g.warp((37, 13), 10, 19)
                else:
                    g.warp((95, 35), 6, 4)
                c.frames(90, 0)
                t.repel(300)
                start = t.state()
                if not original:
                    t.move("R")
                    t.shot("coast33")
                    t.move("R", border=(0x250D, 0, 13))
                    for key in "R" + "D" * 6 + "R" * 9:
                        t.move(key)
                for _ in range(5):
                    t.move("R")
                assert t.state() == (0x250D, 15, 19, 8)
                if original:
                    t.shot("antes")
                    before = t.frames["antes"]
                    continue
                t.shot("porto")
                assert before != t.frames["porto"]
                saved = t.svc.save_and_continue(folder / "canal.sav")
                assert t.state() == (0x250D, 15, 19, 8) and g.unlocked()
                t.repel(300)
                for _ in range(5):
                    t.move("L")
                t.shot("volta")
                for key in "L" * 9 + "U" * 6 + "L":
                    t.move(key)
                t.shot("divisa")
                t.move("L", border=(0x5F23, 7, 4))
                t.move("L")
                assert t.state() == start and all(step[-1] == 8 for step in t.track)
                for x, y, shot in (
                    (3, 2, "noroeste"),
                    (24, 3, "cape-brink"),
                    (42, 9, "leste"),
                ):
                    g.warp((37, 13), x, y)
                    c.frames(90, 0)
                    t.shot(shot)
                data = dict(
                    rom=sha256(cart.read_bytes()).hexdigest(),
                    partida=start,
                    passos=t.track,
                    continue_sha256=saved,
                    telas={"antes": before, **t.frames},
                )
                (dest / "trajeto.json").write_text(json.dumps(data) + "\n")
            finally:
                c.stop()


if __name__ == "__main__":
    for ed in ("Normal", "Hard"):
        visit(bridge(Path(sys.argv[1])), ed, Path(sys.argv[2]))
