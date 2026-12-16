"""Reabrir baterias do #253 na costa e nas divisas com o mGBA."""

import ctypes
import json
from pathlib import Path
from runpy import run_path
import struct
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "alerta-234"))
from legado import load
from percursos import (
    BASE,
    LEFT,
    RIGHT,
    UP,
    DOWN,
    move,
    check,
    start,
    photo,
    cold,
    digest,
)

M = run_path(str(HERE.parents[2] / "mods/hoenn/gen1-4-costa-234/montar.py"))
POINTS = {
    "06": (8, 7, 15, False),
    "06-mar": (8, 4, 15, True),
    "07": (30, 19, 36, False),
    "08": (30, 19, 57, False),
    "09": (30, 16, 86, False),
    "leste": (8, 22, 6, False),
    "sul": (61, 66, 2, False),
    "telhado": (8, 19, 0, True),
}
# Vizinho, posição do SAVE, direção, mapa e coordenadas de chegada.
LINKS = (
    ((37, 38), 0, 6, LEFT, 8, 23, 6),
    ((37, 40), 19, 49, DOWN, 8, 19, 0),
    ((91, 82), 2, 0, UP, 8, 8, 19),
    ((90, 53), 0, 2, LEFT, 30, 23, 57),
    ((76, 17), 0, 25, LEFT, 30, 23, 85),
    ((37, 60), 16, 79, DOWN, 61, 64, 0),
)
BACK = {UP: DOWN, DOWN: UP, LEFT: RIGHT}
KEYS = {"L": (LEFT, -1, 0), "R": (RIGHT, 1, 0), "U": (UP, 0, -1), "D": (DOWN, 0, 1)}


def window(g, rows, old):
    # Comparar a janela em RAM antes do primeiro passo.
    w, h, data = (g.c.read32(0x03002610 + i) for i in (0, 4, 8))
    x, y = g.position()
    cells = []
    for group, n, c, r, a, b in rows:
        if (group, n) != g.location() or not (x <= c < x + 15 and y <= r < y + 14):
            continue
        assert c < w and r < h
        word = g.c.read16(data + 2 * (r * w + c)) & 65535
        assert word == (a if old else b), (c - 7, r - 7, hex(word), hex(a), hex(b))
        cells.append([c - 7, r - 7, word])
    assert cells
    g.meta.setdefault("janelas", []).append(cells)


def path(g, sequence):
    for direction in sequence:
        key, dx, dy = KEYS[direction]
        x, y = g.position()
        move(g, key, x + dx, y + dy)


def shore(g, tag):
    n, x, y, _ = POINTS[tag]
    loc = (37, n)
    if tag == "09":
        path(g, "RRR")
        x = 19
    if tag == "07":
        assert g.actors()["10"] == [18, 36], g.actors()
        g.press(LEFT, 1, 42)
        g.press(1, 2, 90)
        photo(g, "07-item")
        g.chat()
        assert "10" not in g.actors()
    g.press(RIGHT, 20, 40)
    check(g, loc, x, y, False)
    g.press(1, 2, 100)
    g.chat()
    check(g, loc, x + 1, y, True)
    cold(g, tag + "-surf")
    if tag == "07":
        assert "10" not in g.actors()
        path(g, "UULLLDDDDDDRRRUUUU")
    if tag == "sul":
        path(g, "DDDLLLLLLLRRRRRRRUUU")
    move(g, LEFT, x, y, surf=False)
    if tag == "08":
        path(g, "DLLLL")
        photo(g, tag + "-oeste")
        path(g, "RRRRUUU")
        photo(g, tag + "-norte")
        path(g, "DD")
    if tag == "09":
        path(g, "DLLLLLLL")
        move(g, UP, 3, 7, (57, 2))
        photo(g, tag + "-casa")
        move(g, DOWN, 12, 87, loc)
        path(g, "RRRRU")
    photo(g, tag + "-terra")
    if tag == "leste":
        path(g, "LLU")
        move(g, UP, 25, 23, (46, 0))
        photo(g, "ginasio")
        move(g, DOWN, 20, 5, (37, 8))
        path(g, "DRR")
    cold(g, tag + "-fim")
    if tag == "07":
        assert "10" not in g.actors()


def harbor(g, tag, *, short=False):
    if tag == "06":
        path(g, "LL" if short else "LLL")
        cold(g, "06-extremo")
        path(g, "RRRRDD" if short else "RRRRRDD")
        photo(g, "06-rampa")
        path(g, "R")
        g.press(RIGHT, 20, 40)
        check(g, (37, 8), 10, 17, False)
        photo(g, "06-barco")
        path(g, "L")
        path(g, "UULL")
        move(g, UP, 11, 14, (76, 47))
        move(g, DOWN, 7, 15, (37, 8))
    elif tag == "06-mar":
        path(g, "LRRRRR")
        cold(g, "06-sob")
        path(g, "LLLL")
    else:
        path(g, "LL")
        for x in range(17, 23):
            g.press(DOWN, 20, 40)
            check(g, (37, 8), x, 0, True)
            photo(g, f"telhado-{x}")
            if x < 22:
                move(g, RIGHT, x + 1, 0)
        cold(g, "telhado-leste")
        path(g, "LLL")
        move(g, UP, 19, 49, (37, 40))
        move(g, DOWN, 19, 0, (37, 8))
    cold(g, tag + "-fim")


def cases():
    for tag, (n, x, y, surf) in POINTS.items():
        yield tag, (37, n), x, y, surf, None
    for room, x, y, key, n, u, v in LINKS:
        yield "%d-%d" % room, room, x, y, room != (37, 60), (key, n, u, v)


def run(core, ed, base, folder, out, selection, *, retreat=None):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    out.mkdir(exist_ok=True, parents=True)
    rows = list(
        struct.iter_unpack("<4BHH", M["extension"]((folder / name).read_bytes())[:-2])
    )
    if retreat:
        # A cabeça da tabela é histórica. Aplicar as substituições da nova
        # ponta em sequência para comparar a RAM depois de Continue.
        final = {(37, 8, x + 7, y + 7): new for x, y, _, new in retreat["edits"]()}
        rows = [
            (g, m, x, y, a, final.get((g, m, x, y), b)) for g, m, x, y, a, b in rows
        ]
    with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as ar:
        data = ar.read("A/lilycove.sav")
    for tag, room, x, y, surf, link in cases():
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
                        start(g, room, x, y, surf)
                        cold(g, tag + "-base")
                    check(g, room, x, y, surf)
                    window(g, rows, old)
                    if not old:
                        photo(g, tag + "-atual")
                        if link:
                            key, n, u, v = link
                            move(g, key, u, v, (37, n))
                            photo(g, tag + "-ida")
                            cold(g, tag + "-lado")
                            move(g, BACK[key], x, y, room)
                            cold(g, tag + "-volta")
                            window(g, rows, False)
                        elif tag in ("06", "06-mar", "telhado"):
                            harbor(g, tag, short=bool(retreat))
                        else:
                            shore(g, tag)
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
