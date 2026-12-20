"""Percursos dos quatro pontos das fotos, com uma partida de teste por posição."""

from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import sys, json

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [
    str(ROOT / "Aqui/ia5-camaras-e-treino/sem-bases"),
    str(ROOT / "tools/hoenn"),
]
from prova import Run, bridge, game, FIELD, fast
from divisas_248 import Trip, KEYS

R, V, S = 0x600C, 0x2505, 0x2524
CASES = {
    "mata": (R, 23, 75, 8),
    "areia": (R, 28, 58, 1),
    "diagonal": (R, 31, 62, 8),
    "farol": (V, 19, 32, 8),
    "antigo": (V, 19, 33, 8),
    "sul": (V, 34, 38, 8),
}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def run(lib, base, roms, out, ed, phase):
    folder = out / ed
    folder.mkdir(parents=True, exist_ok=True)
    c = bridge(lib)
    name, seed = game(ed)
    before, after = base / name.name, roms / name.name
    orig = phase == "antes"
    cart = before if orig else after
    log = dict(rom=digest(cart), seed=digest(seed), cases={})
    for case, source in CASES.items():
        print(ed, phase, case, flush=True)
        row = log["cases"][case] = dict(start=source, steps=[], screens={}, saves={})
        file = folder / f"{case}-antes.sav"
        with TemporaryDirectory() as tmp:
            g = Run(c, cart, seed if orig else file, Path(tmp), FIELD)
            t = Trip(g, folder)

            def state():
                return t.state()

            def check(goal):
                assert tuple(goal) == state() and g.unlocked(), (
                    case,
                    goal,
                    state(),
                    g.unlocked(),
                )

            def shot(label):
                ident = f"{case}-{label}"
                t.shot(ident)
                row["screens"][ident] = [state(), t.frames[ident]]

            def resume(label):
                loc = state()
                path = folder / f"{case}-{label}.sav"
                sha = t.svc.save_and_continue(path)
                c.frames(80, 0)
                for _ in range(32):
                    if g.unlocked():
                        break
                    g.press(2, 2, 60)
                check(loc)
                row["saves"][label] = [loc, sha]
                shot(label)

            def move(d, wall=False, mode=None, border=None):
                start = state()
                if wall:
                    for _ in range(3):
                        g.press(KEYS[d][0], 2, 48)
                        check(start)
                else:
                    t.move(d, border=border)
                    assert state()[3] == (mode or start[3]), (start, d, state())
                row["steps"].append([start, d, state(), wall])

            def walk(path):
                for d in path:
                    move(d)

            try:
                if orig:
                    # O posicionamento, a velocidade do texto e o repelente só preparam a bateria.
                    fast(c)
                    g.warp(divmod(source[0], 256), *source[1:3])
                    t.repel(500)
                    c.frames(160, 0)
                    check(source)
                    resume("antes")
                    if case == "farol":
                        walk("D")
                        walk("U")
                    continue
                row["old_save"] = digest(file)
                c.frames(130, 0)
                target = {"antigo": (V, 19, 32, 8), "sul": (V, 37, 32, 8)}.get(
                    case, source
                )
                check(target)
                shot("depois")
                if case == "mata":
                    walk("DDDD")
                    shot("limite")
                    move("D", border=(S, 55, 0))
                    shot("outra-margem")
                    move("U", border=(R, 23, 79))
                    walk("UUUU")
                    walk("UUULLRRDDD")
                    shot("volta")
                elif case == "diagonal":
                    move("R")
                    move("R", True)
                    walk("U")
                    move("R")
                    move("R", True)
                    walk("LDL")
                elif case == "areia":
                    walk("LLRR")
                    move("R", True)
                else:
                    move("D", True)
                    walk("UD")
                check(target)
                resume("retorno")
            finally:
                c.stop()
    (folder / f"{phase}.json").write_text(json.dumps(log, indent=1) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), *sys.argv[5:])
