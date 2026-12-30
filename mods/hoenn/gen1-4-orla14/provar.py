"""Percursos de campo do aviso #363 em mGBA, a partir do save do #367."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
game = run_path(str(HERE.parent / "gen1-4-dewford-praia/provar.py"))
DIR = game["field"]["DIR"]

# Os espaços indicam fotos. Cada linha é contínua, inclusive na volta.
# Na Rota 21, seguir o lado oeste ao descer e o leste ao subir.
WALKS = {
    "mata": ((37, 32, 19, 56), False, "LL LLL RRR RRRR LLLL LL"),
    "praia": (
        (37, 46, 37, 43),
        True,
        "LLLLLL LLLLLL LLLLLL LLLLLL LLLLLL LLLLLL DDDD D DDDD DDD D RRRRR U UUUU UUU U UUUU",
    ),
    "telhado": (
        (90, 27, 7, 4),
        True,
        "R RRR RRRR RRR LLL LLLL DD DDDD D RRRRR RRRRRR UUU UUU DDD DDDD LLLLLL LLLLL UUU UUUU LLL L",
    ),
    "cerca": ((94, 24, 7, 1), True, "R DDD RR DD LL L UUUUU"),
    "degrau": (
        (37, 18, 3, 23),
        False,
        "RRRR RRR UUU DD D DDD DD UU UUU RR LL U U LLL LLLL DD",
    ),
    "porto": ((37, 37, 1, 10), True, "RRR RRR LLL LLL"),
    "areia": (
        (37, 37, 9, 16),
        True,
        "DDDD RRRRRR RRRRR DDDDD DDDDD DDDDD DDDDD RRR R RRRR RRR R DDDDD L LLLL LLL L UUUUU",
    ),
    "sul": (
        (37, 38, 119, 17),
        True,
        "LLLLLLLL UULLLLLLLL LLDLLLLLL ULLLLLLLL UULLLLLLLLDDD LLDLLLLLL LLLLLLLL LLLLLLLL LLLLLLLL ULLLLLLDLL ULLLLLLDLL ULLLLDLLLL ULLLLLLLDL ULULLLLLLLDD UULLLLLLL L LLLLL RRRRR R",
    ),
    "recife": (
        (37, 38, 10, 10),
        True,
        "LLLL LLLL LL L DDDDD LLLL RRRR UUUUU R RRRR RRRRRR",
    ),
    "ilha": ((37, 8, 7, 19), True, "D DDD DDDD D RRRRR U UU R R UUUUU L LLLLLL U"),
    "pallet": (
        (37, 0, 7, 26),
        True,
        (
            "DDD D DDDDDDDD DDDDDD DDDDDDLLLLL DRRDDDDDLLLL DDDRRRD DDDDDD DDDRDDDL DRRDDDDDDLLL D DDDDRRDDDLL DDDDDDD DDDDDDD DDDDDDD DDDDDDD DDDDDD RRDDDRDDDLLL DDR D "
            "U UURR UUURRRRRRRRRRRRRR UUUUUURR LUUUUULLUUURRRD UUUUUU UUUUULLUU UURUUUU LLUUUUUURRR LLUUUURUUR U UUUUULUU UUUULUUURR UUUUUU UUUUUULU UUULLUUUR UUUUR LLLLULLLLLLUU UUUUUUUUU U UUU"
        ),
    ),
}


# Duas margens separadas por recifes, pelo lado de fora e pelo porto.
ISLANDS = {
    "birth": (
        (95, 9, 0, 6),
        True,
        (
            "RRRR RRR R R UUUUUU UUUUU RRRRRRR RRRRRRR RRRRRRR RRRRRR DDDDD R R L L DDDDDDD "
            "UUUUUU UUUUUU LLLLLL LLLLLLL LLLLLLL LLLLLLL DDDDDD DDDDDD DDDDDDD RRRRRR RRRRR DDDDDDDD "
            "RRRRRR UUUUUUUU RRRRR RRRRR DDDD DDDD LLLLL LLLLL LLLLLL LLLLL LLLLLL UUUUUUU UUUUUUU UU L L LLLLLLL"
        ),
    ),
    "birth-cais": (
        (95, 11, 7, 1),
        True,
        "LLLLLLL L LLLLL DDD LL LLLL LLLLL UUUU UUUU DDDD DDDD RRRRR RRRR RRRR RRR DDD R RRRRR UUUU",
    ),
    "navel": (
        (92, 31, 6, 0),
        True,
        "DDDD DDD L D DDD DDDD RRRR RRRR RRR UU DD DDD LLLLLLL LLLLL LLL UUUUU UUUUU U U UUUU",
    ),
    "sea524": ((95, 24, 30, 0), True, "DDD UUU"),
    "scene038": ((92, 32, 1, 4), True, "DDDD DDD UUU UUUU"),
}


# A posição esperada de cada lado é independente do resultado do emulador.
def adjacent(pos, key):
    a, b, x, y = pos
    _, dx, dy = DIR[key]
    x += dx
    y += dy
    for g, n, w, h, side, other, ox, oy in [
        (95, 9, 8, 8, "R", (36, 56), -8, 7),
        (36, 56, 30, 30, "R", (95, 10), -30, -5),
        (36, 58, 17, 13, "R", (95, 11), -17, -4),
        (92, 31, 7, 8, "D", (36, 59), 0, -8),
        (37, 46, 40, 48, "D", (90, 47), 0, -48),
        (90, 47, 8, 8, "D", (90, 48), 0, -8),
        (90, 27, 8, 8, "R", (37, 49), -8, 9),
        (94, 24, 8, 8, "R", (37, 18), -8, 19),
        (37, 37, 24, 60, "R", (91, 41), -24, -39),
        (91, 41, 8, 8, "R", (91, 37), -8, 0),
        (37, 8, 24, 20, "R", (37, 38), -24, 0),
        (37, 8, 24, 20, "D", (91, 82), -6, -20),
        (91, 82, 8, 8, "D", (95, 62), 0, -8),
        (91, 82, 8, 8, "R", (91, 60), -8, 1),
        (37, 0, 26, 30, "D", (37, 39), 0, -30),
        (37, 39, 24, 50, "D", (37, 40), 0, -50),
        (37, 40, 24, 50, "D", (37, 8), 0, -50),
    ]:
        if (a, b) == (g, n) and key == side and (x == w if side == "R" else y == h):
            return (*other, x + ox, y + oy)
        if (a, b) == other and (
            key == "L" and side == "R" and x < 0 or key == "U" and side == "D" and y < 0
        ):
            return (g, n, x - ox, y - oy)
    return a, b, x, y


def run(lib, roms, ed, out, walks):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/revisao-surf-a/{ed}.zip") as z:
        seed.write_bytes(z.read("oeste.sav"))
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    g = game["RoofRun"](c, rom, seed, folder, game["field"]["FIELD"])
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()

    def state():
        return (*g.location(), *g.position())

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    log = {"rom": sha256(rom.read_bytes()).hexdigest(), "passos": []}

    def check(expected, surf, key, image):
        if image:
            c.frames(180, 0)
        if state() != expected or g.surfing() != surf or not g.unlocked():
            photo("erro-" + name)
            raise ValueError((name, key, expected, state(), g.surfing(), g.unlocked()))
        log["passos"].append([key, *expected, surf, image])
        if image:
            photo(image)
            print(ed, image, state(), flush=True)

    def step(key, expected, surf, image):
        old = state()
        for _ in range(2):
            g.press(DIR[key][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if state() != old:
                break
        check(expected, surf, key, image)

    name = "retomada"
    check((90, 80, 1, 1), True, "Continue", "retomada")
    step("R", (90, 89, 0, 0), True, "divisa")
    step("L", (90, 80, 1, 1), True, "volta")
    for name in walks or WALKS:
        start, surf, seq = (ISLANDS if name in ISLANDS else WALKS)[name]
        # Preparar apenas os deslocamentos, com repelente e treinadores já vencidos.
        base = c.read32(0x030052CC)
        c.write16(base + 0x2198 + 2 * 0x21, 500)
        if name in ("areia", "recife", "pallet", "porto", "sul"):
            for i in range(0x500 // 8, 0xB40 // 8, 2):
                c.write16(base + 0x1E30 + i, 0xFFFF)
        g.warp(start[:2], *start[2:])
        check(start, surf, "início", name + "-00")
        for j, keys in enumerate(seq.split(), 1):
            for i, key in enumerate(keys):
                step(
                    key,
                    adjacent(state(), key),
                    surf,
                    f"{name}-{j:02}" if i == len(keys) - 1 else None,
                )
    c.stop()
    (folder / "campo.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for _, *_, img in log["passos"]:
            if img:
                z.write(folder / (img + ".png"), img + ".png")
        z.write(folder / "campo.json", "campo.json")


if __name__ == "__main__":
    run(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        Path(sys.argv[4]),
        sys.argv[5:],
    )
