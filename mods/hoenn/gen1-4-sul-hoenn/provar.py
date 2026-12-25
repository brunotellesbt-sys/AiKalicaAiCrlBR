"""Fotos e controles do mGBA para os três trechos de Surf no sul de Hoenn."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))


def run(lib, src, out, ed, tag):
    c = ctypes.CDLL(str(Path(lib).resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = Path(out) / ed / tag
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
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
        Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(
            folder / f"{name}.png"
        )
        log[name] = state()
        print(tag, name, state(), flush=True)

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

    def atlas(name):
        from validate_atlas_approved_routes import capture_atlas

        start = state()

        def screen(zoom):
            address = c.read32(sea["SYM"]["sJourneyWorldMap"])
            assert address == 0x0203BF00
            point = [c.read8(address + i) for i in (2056, 2057)]
            log[name + zoom + "-GPS"] = point
            if tag == "depois" and name == "128":
                assert point == [128, 96]
            photo(name + zoom)

        capture_atlas(
            dict(
                lib=c,
                s=sea["SYM"],
                press=lambda k: g.press(k, 2, 40),
                step=lambda n: c.frames(n, 0),
                picture=screen,
            )
        )
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert state() == start and g.surfing() and g.unlocked()

    for name, pos in [
        ("128", (0, 43, 118, 28)),
        ("ever", (0, 8, 1, 74)),
        ("131", (0, 46, 29, 36)),
        ("130", (0, 45, 30, 38)),
        ("91", (94, 49, 1, 11)),
        ("nadador131", (0, 46, 34, 28)),
        ("nadador130", (0, 45, 12, 26)),
    ]:
        place(*pos)
        assert g.surfing(), (name, state())
        photo(name)
        if name in ("128", "131"):
            atlas(name)
    for name, pos, direction in [
        ("oeste", (94, 27, 27, 16), "R"),
        ("leste", (94, 25, 0, 21), "L"),
        ("norte-oeste", (94, 27, 27, 11), "R"),
        ("norte-leste", (94, 25, 0, 16), "L"),
    ]:
        place(*pos)
        move(direction, (94, 52, 0, 1 if name.startswith("norte") else 6))
        photo(name)
    legacy = {
        "canal": ((94, 52, 0, 6), (94, 52, 0, 6), "U"),
        "sul": ((95, 96, 13, 3), (0, 46, 29, 36), "D"),
        "42": ((94, 58, 19, 3), (0, 46, 29, 36), "D"),
        "128": ((0, 43, 119, 28), (0, 43, 117, 28), "R"),
        "ever": ((0, 8, 0, 74), (0, 8, 3, 76), "L"),
        "130": ((0, 45, 30, 39), (0, 45, 30, 38), "U"),
        "131": ((0, 46, 29, 39), (0, 46, 29, 36), "D"),
        "91": ((94, 49, 0, 11), (94, 49, 1, 11), "R"),
    }
    if tag == "antes":
        place(0, 43, 119, 28)
        move("R", (0, 8, 0, 68))
        move("L", (0, 43, 119, 28))
        place(0, 46, 29, 39)
        move("D", (95, 96, 13, 0))
        move("U", (0, 46, 29, 39))
    else:
        for pos, direction in [
            ((0, 43, 118, 28), "R"),
            ((0, 8, 1, 74), "L"),
            ((0, 46, 29, 38), "D"),
            ((0, 45, 30, 38), "D"),
            ((94, 49, 1, 11), "L"),
        ]:
            place(*pos)
            wall(direction)
        place(0, 46, 59, 38)
        move("R", (0, 45, 0, 38))
        photo("divisa")
        move("L", (0, 46, 59, 38))
        place(94, 49, 28, 15)
        move("D", (94, 66, 4, 0))
        move("U", (94, 49, 28, 15))
        place(0, 8, 17, 79)
        move("D", (94, 54, 1, 0))
        move("U", (0, 8, 17, 79))
        photo("sul-ever")
        # Percorrer as duas saídas da curva da 90 em todas as faixas.
        place(94, 25, 0, 7)
        for y in range(7, 13):
            move("L", (0, 44, 79, y + 24))
            move("R", (94, 25, 0, y))
            assert g.surfing()
            if y < 12:
                move("D")
        path("RDDDDL")
        for y in range(16, 22):
            move("L", (94, 52, 0, y - 15))
            move("L", (94, 27, 27, y - 5))
            move("R", (94, 52, 0, y - 15))
            move("R", (94, 25, 0, y))
            assert g.surfing()
            if y < 21:
                move("D")
        wall("D")

    for name, (start, target, direction) in legacy.items():
        battery = folder.parent / "antes" / f"{name}.sav"
        if tag == "antes":
            place(*start)
            assert g.surfing()
            log[name + "-save"] = g.save_continue(battery)
            assert state() == start
        else:
            c.stop()
            g.boot(battery)
            c.frames(140, 0)
            assert state() == target and g.surfing() and g.unlocked(), (
                name,
                state(),
                target,
            )
            photo("continue-" + name)
            move(direction)
            assert g.surfing()
        print("Save", name, flush=True)
    c.stop()
    (folder / "run.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    lib, before, after, folder, edition = sys.argv[1:]
    run(lib, before, folder, edition, "antes")
    run(lib, after, folder, edition, "depois")
    out = Path(folder)
    with ZipFile(out / f"{edition}.zip", "w", ZIP_DEFLATED) as z:
        for path in sorted((out / edition).glob("*/*")):
            if path.name not in (
                "inicio.sav",
                "loaded.sav",
                "erro.png",
            ) and path.suffix in {".json", ".png", ".sav"}:
                z.write(path, path.relative_to(out / edition))
