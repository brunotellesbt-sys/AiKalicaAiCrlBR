"""Fotos e controles do mGBA para a Rota 90 e a Artisan Cave."""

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

    def atlas(name, expected):
        from validate_atlas_approved_routes import capture_atlas

        start = state()

        def screen(zoom):
            address = c.read32(sea["SYM"]["sJourneyWorldMap"])
            assert address == 0x0203BF00
            point = [c.read8(address + i) for i in (2060, 2061)]
            log[name + zoom + "-GPS"] = point
            assert point == list(expected), (name, point, expected)
            photo(name + zoom)
            if name == "mapa" and zoom == "atlas-2x":
                # O direcional do Atlas percorre três unidades por toque.
                for label, keys, target in [
                    ("frontier", "LLLLDD", 56),
                    ("artisan", "RRD", 212),
                ]:
                    for key in keys:
                        g.press(sea["field"]["DIR"][key][0], 2, 16)
                    c.frames(30, 0)
                    idx = c.read16(address + 2054)
                    log[label + "-cursor"] = [
                        idx,
                        c.read8(address + 2056),
                        c.read8(address + 2057),
                    ]
                    if tag == "depois":
                        assert idx == target, (label, idx)
                    photo(label)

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

    for name, pt, gps in [
        ("mapa", (94, 27, 14, 19), ((126, 99), (126, 98))),
        ("cursor", (94, 27, 12, 18), ((125, 99), (125, 98))),
        ("curva", (94, 25, 3, 20), ((128, 98), (128, 98))),
        ("ramal", (94, 49, 28, 4), ((119, 98), (119, 98))),
        ("alto", (0, 44, 78, 34), (None, (128, 96))),
        ("oeste-alto", (94, 25, 1, 10), None),
        ("recife", (0, 44, 50, 38), None),
        ("reta", (94, 49, 12, 4), None),
        ("sul", (94, 62, 4, 0), None),
    ]:
        place(*pt)
        assert g.surfing()
        photo(name)
        if gps and gps[tag == "depois"]:
            atlas(name, gps[tag == "depois"])
    legacy = [
        ("zigue", (94, 49, 12, 11), (94, 49, 12, 4)),
        ("borda", (0, 44, 51, 39), (0, 44, 51, 38)),
        ("leste", (0, 44, 79, 34), (0, 44, 78, 34)),
        ("oeste", (94, 25, 0, 10), (94, 25, 1, 10)),
        ("normal", (94, 25, 2, 19), (94, 25, 2, 19)),
    ]
    for name, start, target in legacy:
        save = folder.parent / "antes" / f"{name}.sav"
        if tag == "antes":
            place(*start)
            log[name + "-save"] = g.save_continue(save)
            assert state() == start
        else:
            c.stop()
            g.boot(save)
            c.frames(160, 0)
            photo("continue-" + name)
            assert state() == target and g.surfing() and g.unlocked(), (
                name,
                state(),
                target,
            )
            move("L" if name == "leste" else "R")
            assert g.surfing()

    if tag == "antes":
        place(94, 25, 3, 21)
        wall("D")
        place(94, 49, 14, 11)
        wall("R")
    else:

        def lanes(start, end, direction):
            # Testar ida e volta em seis posições sem reposicionar o jogador.
            place(*start)
            for i in range(6):
                dx, dy = (i, 0) if direction == "D" else (0, i)
                a = (*start[:2], start[2] + dx, start[3] + dy)
                b = (*end[:2], end[2] + dx, end[3] + dy)
                move(direction, b)
                assert g.surfing()
                if i == 2:
                    photo("ida-%d-%d-%d" % (end[0], end[1], end[3]))
                move("U" if direction == "D" else "L", a)
                assert g.surfing()
                if i == 2:
                    photo("volta-%d-%d-%d" % (end[0], end[1], end[3]))
                if i < 5:
                    move("R" if direction == "D" else "D")

        for a, b, d in [
            ((94, 25, 1, 28), (94, 62, 1, 0), "D"),
            ((94, 59, 31, 0), (94, 49, 0, 1), "R"),
            ((94, 49, 31, 1), (94, 50, 0, 1), "R"),
            ((94, 51, 2, 1), (94, 27, 0, 11), "R"),
            ((94, 49, 25, 15), (94, 66, 1, 0), "D"),
            ((94, 27, 27, 11), (94, 52, 0, 1), "R"),
            ((94, 52, 0, 1), (94, 25, 0, 16), "R"),
        ]:
            lanes(a, b, d)
        place(0, 44, 51, 38)
        wall("D")
        # As duas faces do antigo atalho ficam fechadas.
        place(0, 44, 78, 34)
        wall("R")
        place(94, 25, 1, 10)
        wall("L")
        # Percurso contínuo pela vertical da 90, curva da 93 e Artisan.
        path("RRR" + "D" * 18)
        move("D", (94, 62, 4, 0))
        path("D" * 5 + "RRR")
        move("R", (94, 67, 0, 3))
        photo("93")
        move("L", (94, 62, 7, 5))
        path("LLL" + "U" * 5)
        move("U", (94, 25, 4, 28))
        path("U" * 9 + "LLLL")
        move("L", (94, 52, 0, 4))
        move("L", (94, 27, 27, 14))
        path("L" * 15 + "D" * 4)
        photo("partida")
        assert state() == (94, 27, 12, 18)
        path("U" * 4)
        photo("canal")
        path("L" * 12)
        move("L", (94, 51, 2, 4))
        path("LL")
        move("L", (94, 50, 31, 4))
        path("L" * 31)
        move("L", (94, 49, 31, 4))
        path("L" * 31)
        photo("oeste")
        path("R" * 30)
        path("D" * 11)
        move("D", (94, 66, 6, 0))
        path("D" * 27)
        move("D", (94, 88, 15, 0))
        path("D" * 7)
        photo("praia")
        path("R" * 7 + "D" * 11 + "L" * 6)
        assert not g.surfing()
        photo("entrada")
        move("U", (24, 100, 11, 17))
        photo("interior")
        move("D", (94, 88, 16, 18))
        photo("retorno")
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
