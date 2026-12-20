"""Percurso real, usando o save de teste só para iniciar ao lado da enseada."""

from pathlib import Path
import sys, json
from tempfile import TemporaryDirectory
from collections import deque
from struct import unpack_from

ROOT = Path.cwd()
sys.path[:0] = [
    str(ROOT / "Aqui/ia5-camaras-e-treino/sem-bases"),
    str(ROOT / "tools/hoenn"),
]
from prova import Run, bridge, game, FIELD, fast, SYM, capture_atlas
from divisas_248 import Trip
from build_gen1_4_good_rod import pointer, map_header

N = 0x6009
P = 0x600C
S = 0x2524
back = dict(U="D", D="U", L="R", R="L")


def path(data):
    off = pointer(data, pointer(data, map_header(data, P)) + 12)
    queue = deque([(19, 79, "")])
    seen = set()
    while queue:
        x, y, steps = queue.popleft()
        if (x, y) in seen:
            continue
        if (x, y) == (63, 0):
            return steps
        if x < 0 or y < 0 or x >= 76 or y >= 80:
            continue
        if unpack_from("<H", data, off + 2 * (76 * y + x))[0] != 0x112B:
            continue
        seen.add((x, y))
        for dx, dy, d in [(0, -1, "U"), (1, 0, "R"), (-1, 0, "L"), (0, 1, "D")]:
            queue.append((x + dx, y + dy, steps + d))
    raise AssertionError()


def run(ed, folder, lib):
    c = bridge(lib)
    folder = folder / ed
    folder.mkdir(parents=True, exist_ok=True)
    cart, seed = game(ed)
    with TemporaryDirectory() as temp:
        g = Run(c, cart, seed, Path(temp), FIELD)
        t = Trip(g, folder)

        def shot(name):
            print(name, t.state(), flush=True)
            t.shot(name)

        def atlas():
            def picture(label):
                p = c.read32(SYM["sJourneyWorldMap"])
                sel = c.read16(p + 0x806)
                assert sel == 1223 and (c.read8(p + 0x808), c.read8(p + 0x809)) == (
                    65,
                    44,
                )
                print("sel", sel, c.read8(p + 0x808), c.read8(p + 0x809), flush=True)
                shot(label)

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

        def walk(s):
            for step in s:
                t.move(step)
                assert t.state()[3] == 8, t.state()
                if len(t.track) in (13, 26, 66, 97, 145, 185):
                    shot("rota-" + str(len(t.track)))

        try:
            fast(c)
            g.warp((37, 36), 51, 7)
            t.repel(800)
            c.frames(240, 0)
            shot("placa")
            t.move("U")
            t.move("U")
            g.press(64, 20, 40)
            shot("margem")
            g.press(1, 2, 80)
            shot("embarque")
            for _ in range(30):
                if g.unlocked():
                    break
                g.press(1, 2, 55)
            c.frames(120, 0)
            shot("agua")
            walk("U" * 4)
            shot("antes-sul")
            t.move("U", border=(P, 19, 79))
            c.frames(35, 0)
            shot("entrada-sul")
            c.frames(220, 0)
            steps = path(cart.read_bytes())
            walk(steps[:60])
            shot("meio")
            atlas()
            was = t.state()
            t.svc.save_and_continue(folder / "mar.sav")
            assert t.state() == was
            shot("retomada")
            walk(steps[60:])
            shot("antes-norte")
            t.move("U", border=(N, 15, 69))
            c.frames(36, 0)
            shot("entrada-norte")
            walk("U" * 4)
            shot("curva")
            walk("D" * 4)
            t.move("D", border=(P, 63, 0))
            c.frames(40, 0)
            shot("volta-norte")
            walk("".join(back[d] for d in steps[::-1]))
            t.move("D", border=(S, 51, 0))
            c.frames(40, 0)
            shot("volta-sul")
            walk("D" * 4)
            t.move("D")
            t.move("D")
            t.move("D")
            shot("terra")
            assert t.state() == (S, 51, 7, 1)
            (folder / "passos.json").write_text(json.dumps(t.track) + "\n")
        except:
            shot("erro")
            raise
        finally:
            c.stop()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
