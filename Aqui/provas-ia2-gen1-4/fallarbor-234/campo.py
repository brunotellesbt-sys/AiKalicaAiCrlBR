"""Reabre as partidas do #254 em Fallarbor e nas duas rotas vizinhas."""

import ctypes, json, sys, struct
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "costa-234"))
from costa import (
    BASE,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    move,
    path,
    photo,
    cold,
    load,
    start,
    check,
    window,
    digest,
)

M = run_path(str(HERE.parents[2] / "mods/hoenn/gen1-4-fallarbor/montar.py"))
TOWN, WEST, EAST = (0, 13), (0, 29), (0, 28)
POINTS = {
    "01": (TOWN, 17, 19, False),
    "02": (TOWN, 2, 24, False),
    "sul": (TOWN, 11, 25, False),
    "oeste": (WEST, 39, 16, False),
    "leste": (EAST, 0, 14, False),
    "rio": (WEST, 32, 28, True),
}


def cases():
    for tag, row in POINTS.items():
        yield tag, *row


def visit(g, tag, rows):
    if tag == "01":
        path(g, "DDDDLLL")
        photo(g, "porta")
        move(g, UP, 27, 56, (87, 3))
        photo(g, "interior")
        cold(g, "ginasio")
        move(g, DOWN, 14, 23, TOWN)
        photo(g, "fachada")
        path(g, "RRRRUUUUUUU")
        photo(g, "loja")
        path(g, "DDDL")
    elif tag == "02":
        path(g, "UDDLL")
        photo(g, "barranco")
        for x in range(20):
            g.press(DOWN, 18, 35)
            check(g, TOWN, x, 25, False)
            if x != 19:
                move(g, RIGHT, x + 1, 25)
        photo(g, "sudeste")
        cold(g, "canto")
        path(g, "L" * 17 + "U")
    elif tag == "sul":
        path(g, "UUU")
        g.press(UP, 20, 38)
        check(g, TOWN, 11, 22, False)
        photo(g, "lateral")
        path(g, "DDD")
    elif tag == "oeste":
        move(g, RIGHT, 0, 16, TOWN)
        photo(g, "oeste-ida")
        cold(g, "oeste-lado")
        path(g, "DD")
        move(g, LEFT, 39, 18, WEST)
        path(g, "LLRRUU")
    elif tag == "leste":
        move(g, LEFT, 19, 14, TOWN)
        photo(g, "leste-ida")
        cold(g, "leste-lado")
        path(g, "DDD")
        move(g, RIGHT, 0, 17, EAST)
        path(g, "RLUUU")
    elif tag == "rio":
        path(g, "DDDD")
        photo(g, "curva")
        path(g, "UUUUUU")
        photo(g, "paredao")
        path(g, "DD")
    room, x, y, surf = POINTS[tag]
    check(g, room, x, y, surf)
    photo(g, tag + "-retorno")
    cold(g, tag + "-fim")
    window(g, rows, False)


def run(core, ed, base, folder, out, selection):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    out.mkdir(exist_ok=True, parents=True)
    rows = list(struct.iter_unpack("<4BHH", M["extension"]()[:-2]))
    with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as ar:
        data = ar.read("A/lilycove.sav")
    for tag, room, x, y, surf in cases():
        if selection and tag not in selection:
            continue
        report = {}
        for old, root in ((True, base), (False, folder)):
            print(ed, tag, root, flush=True)
            rom = (root / name).resolve()
            with TemporaryDirectory() as tmp:
                save = Path(tmp) / "jogo.sav"
                save.write_bytes(
                    data if old else (out / (tag + "-base.sav")).read_bytes()
                )
                g = load(core, rom, out, save)
                try:
                    g.meta["rom"] = digest(rom)
                    if old:
                        core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
                        start(g, room, x, y - 1 if tag == "02" else y, surf)
                        if tag == "02":
                            move(g, DOWN, x, y)
                        if tag in ("01", "02"):
                            g.press(UP, 1, 42)
                            photo(g, tag + "-foto")
                        cold(g, tag + "-base")
                    check(g, room, x, y, surf)
                    window(g, rows, old)
                    if not old:
                        photo(g, tag + "-atual")
                        visit(g, tag, rows)
                    report["antes" if old else "depois"] = g.meta
                except Exception:
                    photo(g, tag + "-erro")
                    raise
                finally:
                    core.stop()
        (out / (tag + ".json")).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O.")
    bridge, base, roms, out, ed, *selected = sys.argv[1:]
    core = ctypes.CDLL(bridge)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    run(core, ed, Path(base), Path(roms), Path(out) / ed, selected)
