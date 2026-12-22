"""Check the port and the four Surf routes in mGBA."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))
POINTS = {
    "131-sul": (0, 46, 50, 37),
    "131-rocha": (0, 46, 50, 31),
    "130-divisa": (0, 46, 58, 37),
    "130-base": (0, 45, 53, 34),
    "126-oeste": (0, 41, 4, 62),
    "126-canal": (0, 41, 38, 78),
    "canal-volta": (93, 97, 3, 0),
    "126-leste": (0, 41, 57, 77),
    "127-canto": (0, 41, 79, 77),
    "127-limite": (0, 42, 4, 77),
    "porto": (37, 44, 59, 6),
}


def run(lib, src, out, ed, tag):
    c = ctypes.CDLL(str(Path(lib).resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = Path(out) / ed / tag
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    rom = Path(src) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {"sha256": sha256(rom.read_bytes()).hexdigest()}
    g = sea["SeaRun"](c, rom, seed, folder, sea["field"]["FIELD"])
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()

    def state():
        return (*g.location(), *g.position())

    def place(group, number, x, y):
        g.warp((group, number), x, y)
        c.frames(180, 0)
        assert state() == (group, number, x, y) and g.unlocked(), state()
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def photo(name):
        pixels = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(folder / f"{name}.png")
        log[name] = state()

    def move(direction, target=None, blocked=False):
        key, dx, dy = sea["field"]["DIR"][direction]
        pt = state()
        dest = pt if blocked else target or (*pt[:2], pt[2] + dx, pt[3] + dy)
        for _ in range(2):
            g.press(key, 8, 210 if target else 48)
            if not g.unlocked():
                c.frames(100, 0)
                if not g.unlocked():
                    g.resume_walk()  # Chamada do Rotom durante a travessia.
            if state() != pt:
                break
        if state() != dest or not g.unlocked():
            photo("erro")
            raise AssertionError((pt, direction, state(), dest))
        log.setdefault("steps", []).append([pt, direction, state()])

    def path(directions):
        for d in directions:
            move(d)

    def wall(d):
        move(d, blocked=True)

    for name, pt in POINTS.items():
        place(*pt)
        assert bool(g.surfing()) == (pt[0] != 37)
        photo(name)
        if tag == "antes":
            continue
        if name == "131-sul":
            path("DD")
            wall("D")
            path("UU")
        elif name == "131-rocha":
            wall("D")
            path("RDD")
            wall("R")
            path("UUL")
            place(0, 46, 49, 35)
            wall("L")
        elif name == "130-divisa":
            path("DDR")
            move("R", (0, 45, 0, 39))
            wall("D")
            move("L", (0, 46, 59, 39))
            path("LUU")
        elif name == "130-base":
            wall("D")
        elif name == "126-oeste":
            path("LL")
            wall("L")
            path("RR")
        elif name == "126-canal":
            wall("U")
            path("LLRRRRRLLL")
            path("D")
            move("D", (93, 97, 3, 0))
            photo("canal-retorno")
            move("U", (0, 41, 38, 79))
            path("U")
            assert g.surfing()
        elif name == "126-leste":
            wall("D")
            wall("L")
            path("RRLL")
        elif name == "127-limite":
            for _ in range(3):
                wall("D")
                path("R")
            wall("D")
            wall("R")
            for _ in range(7):
                path("L")
                wall("D")
            move("L", (0, 41, 79, 77))
            wall("D")
            move("R", (0, 42, 0, 77))
            path("RRRR")
        elif name == "porto":
            wall("R")
            path("DR")
            wall("U")
            wall("R")
            path("DDDRRRR")
            move("U", (76, 48, 11, 14))
            photo("terminal")
            move("D", (37, 44, 64, 10))
            path("LLLLUUULU")
        if name != "131-rocha":
            assert state() == pt, (name, state())
    if tag == "antes":
        path("RR")
        assert state() == (37, 44, 61, 6)
        photo("falha")
    else:
        log["save"] = g.save_continue(folder / "cerca.sav")
        assert state() == POINTS["porto"]
        wall("R")
        photo("continue")
    c.stop()
    (folder / "run.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*sys.argv[1:])
