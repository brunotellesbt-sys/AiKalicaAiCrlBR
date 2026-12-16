"""Provas do cais de Cinnabar, da Rota 104 e das aberturas nas Rotas 115 e 123."""

import sys, ctypes, json
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "costa-234"))
from costa import (
    BASE,
    load,
    start,
    move,
    check,
    cold,
    photo,
    digest,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    path,
    window,
)
import struct

M = run_path(str(ROOT / "mods/hoenn/gen1-4-recuo/montar.py"))
C = (37, 8)
R = (0, 19)
KEY = {"U": UP, "D": DOWN, "L": LEFT, "R": RIGHT}
CASES = {
    "porta": (C, 7, 15, False),
    "ponta": (C, 7, 15, False),
    "surf": (C, 4, 16, True),
    "item": (R, 38, 15, False),
    "mar": (R, 2, 50, True),
    "sul": (R, 12, 79, True),
    "norte": (R, 17, 0, False),
    "leste": (R, 39, 62, False),
    "115": ((0, 30), 31, 70, False),
    "123a": ((0, 38), 41, 17, False),
    "123b": ((0, 38), 55, 17, False),
    "123c": ((0, 38), 70, 15, False),
    "123d": ((0, 38), 80, 17, False),
    "115-salto": ((0, 30), 30, 68, False),
    "123-salto": ((0, 38), 72, 16, False),
}
CROSS = {
    "sul": (DOWN, 20, 12, 0, UP),
    "norte": (UP, 3, 17, 59, DOWN),
    "leste": (RIGHT, 0, 0, 12, LEFT),
}


def setup(g, tag):
    room, x, y, surf = CASES[tag]
    g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
    if tag == "norte":
        g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x5A, 7)
    start(g, room, x, y, surf)
    if tag == "ponta":
        path(g, "LLL")
    if tag == "surf":
        move(g, UP, 4, 15)
    if tag == "item":
        g.press(LEFT, 1, 42)
    cold(g, tag + "-base")
    if tag in ("115", "123a", "123b", "123c", "123d"):
        g.press(UP if tag == "115" else RIGHT, 24, 60)
        check(g, room, x, y, surf)
        photo(g, tag + "-bloqueio")
    if tag.endswith("-salto"):
        jump(g, tag, "antes")


def jump(g, tag, stage):
    room, x, y, surf = CASES[tag]
    if tag == "115-salto":
        move(g, DOWN, x, y + 2)
    else:
        move(g, LEFT, x - 2, y)
    photo(g, tag + "-pouso-" + stage)


def test(g, tag):
    room, x, y, surf = CASES[tag]
    if tag == "ponta":
        x, y = 5, 15
    if tag == "surf":
        x, y = 4, 15
    check(g, room, x, y, surf)
    photo(g, tag + "-atual")
    if room == C:
        rows = struct.iter_unpack("<4BHH", M["extension"]()[:-2])
        window(g, list(rows), False)
    if tag == "ponta":
        g.press(LEFT, 20, 42)
        check(g, C, 5, 15, False)
        path(g, "RR")
        move(g, UP, 11, 14, (76, 47))
        cold(g, tag + "-dentro")
        move(g, DOWN, 7, 15, C)
        path(g, "LL")
    elif tag == "porta":
        path(g, "RRDDR")
        photo(g, tag + "-barco")
        path(g, "LUULL")
    elif tag == "surf":
        path(g, "RRRR")
        cold(g, tag + "-ponte")
        path(g, "LLLL")
        path(g, "UUUU")
        photo(g, tag + "-lateral")
        path(g, "DDDD")
    elif tag == "item":
        assert g.actors()["21"] == [39, 15]
        path(g, "DU")
        g.press(RIGHT, 1, 42)
        g.press(1, 2, 90)
        photo(g, tag + "-coleta")
        g.chat()
        assert "21" not in g.actors()
        move(g, RIGHT, 39, 15)
        g.press(RIGHT, 32, 45)
        check(g, R, 39, 15, False)
        cold(g, tag + "-livre")
        assert "21" not in g.actors()
        path(g, "L")
    elif tag in CROSS:
        key, n, u, v, back = CROSS[tag]
        move(g, key, u, v, (0, n))
        cold(g, tag + "-vizinho")
        move(g, back, x, y, R)
    elif tag == "mar":
        g.press(LEFT, 24, 42)
        check(g, R, 2, 50, True)
        path(g, "RL")
    elif tag.endswith("-salto"):
        jump(g, tag, "depois")
        cold(g, tag + "-fim")
        return
    else:
        step = "U" if tag == "115" else "R"
        path(g, step)
        cold(g, tag + "-abertura")
        path(g, step)
        photo(g, tag + "-outro-lado")
        path(g, "DD" if tag == "115" else "LL")
    check(g, room, x, y, surf)
    cold(g, tag + "-fim")


def run(core, ed, base, current, out, tags):
    out.mkdir(exist_ok=True, parents=True)
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as z:
        data = z.read("A/lilycove.sav")
    fails = []
    for tag in tags or CASES:
        record = {}
        print(ed, tag, flush=True)
        for old, folder in ((True, base), (False, current)):
            rom = (folder / name).resolve()
            with TemporaryDirectory() as tmp:
                seed = Path(tmp) / "origem.sav"
                seed.write_bytes(
                    data if old else (out / f"{tag}-base.sav").read_bytes()
                )
                g = load(core, rom, out, seed)
                try:
                    g.meta["rom"] = digest(rom)
                    before = g.progress()
                    (setup if old else test)(g, tag)
                    assert g.progress() == before
                    record["antes" if old else "depois"] = g.meta
                except Exception as e:
                    photo(g, tag + "-erro")
                    import traceback

                    traceback.print_exc()
                    print(
                        g.actors(), g.location(), g.position(), g.surfing(), flush=True
                    )
                    fails.append(tag)
                    break
                finally:
                    core.stop()
        if tag not in fails:
            (out / (tag + ".json")).write_text(json.dumps(record, indent=1) + "\n")
    if fails:
        raise ValueError(fails)


if __name__ == "__main__":
    lib, base, current, out, ed, *tags = sys.argv[1:]
    c = ctypes.CDLL(lib)
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    run(c, ed, Path(base), Path(current), Path(out) / ed, tags)
