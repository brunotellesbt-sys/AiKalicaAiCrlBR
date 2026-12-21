"""Conferir passagem, praia e baterias no mGBA."""

import ctypes, sys, json
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "gen1-4-fire-emerald"))
field = run_path(str(ROOT / "Aqui/ia6-kanto/margens/campo.py"))
title = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))


class RoofRun(field["Regional"]):
    boot = title["FireRun"].boot


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    def boot(rom, battery):
        g = RoofRun(c, rom, battery, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def state():
        return (*g.location(), *g.position())

    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    result = {
        key: sha256(path.read_bytes()).hexdigest()
        for key, path in (("antes", old), ("depois", new))
    }
    town, sea, port = (37, 8), (37, 38), (0, 22)
    result["percursos"] = []

    def check(target, surf):
        if state() != target or g.surfing() != surf or not g.unlocked():
            photo("stop")
            raise AssertionError((target, surf, state(), g.surfing(), g.unlocked()))

    def warp(key, x, y, surf=False):
        g.warp(key, x, y)
        c.frames(90, 0)
        check((*key, x, y), surf)

    def walk(path, surf=False, wall=False):
        result["percursos"].append([state(), path, surf, wall])
        for letter in path:
            key, dx, dy = field["DIR"][letter]
            a, b, x, y = start = state()
            dest = start if wall else (a, b, x + dx, y + dy)
            if dest[:3] == (*town, 24):
                dest = (*sea, 0, y)
            elif dest[:3] == (*sea, -1):
                dest = (*town, 23, y)
            for _ in range(2):
                g.press(key, 7, 65)
                if not g.unlocked():
                    g.resume_walk()
                if state() != start:
                    break
            check(dest, surf)

    def save(name, surf=False):
        battery = folder / (name + ".sav")
        target = state()
        result[battery.name] = g.save_continue(battery)
        c.frames(80, 0)
        check(target, surf)
        return battery

    for name, k, x, y, wet, after, path in (
        ("leste", town, 23, 4, True, False, "DDL"),
        ("quina", town, 23, 0, True, False, "LLL"),
        ("norte", town, 19, 0, True, False, "RRRRDDDDDDL"),
        ("mar", sea, 0, 4, True, True, "UUDDDDD"),
        ("placa", town, 22, 6, False, False, "RUUUUUU"),
        ("casa", town, 14, 1, False, False, "URRRRRRRRR"),
        ("banca", port, 3, 11, False, False, "LDD"),
        ("ponte", port, 5, 15, False, False, "UUUU"),
    ):
        print(ed, name, flush=True)
        g = boot(old, seed)
        warp(k, x, y, wet)
        photo(name + "-antes")
        battery = save(name + "-antes", wet)
        c.stop()
        g = boot(new, battery)
        c.frames(90, 0)
        check((*k, x, y), after)
        photo(name + "-depois")
        walk(path, after)
        save(name + "-depois", after)
        walk("".join(field["BACK"][letter] for letter in path[::-1]), after)
        check((*k, x, y), after)
        c.stop()

    g = boot(new, seed)
    warp(town, 12, 1)
    walk("U" + "R" * 11 + "D" * 6 + "L")
    walk("U", wall=True)
    walk("RU")
    walk("L", wall=True)
    walk("UUUULLL")
    walk("D", wall=True)
    photo("beiral")
    save("beiral")
    walk("L" * 8)
    check((*town, 12, 1), False)
    c.stop()

    g = boot(new, seed)
    warp(port, 4, 16)
    walk("U")
    walk("L", wall=True)
    walk("D" + "R" + "U" * 6)
    save("ponte")
    walk("D" * 6 + "L")
    check((*port, 4, 16), False)
    c.stop()

    g = boot(new, seed)
    warp(town, 23, 8, True)
    walk("RUUUUUU", True)
    walk("U", True, wall=True)
    walk("DDDDDDL", True)
    check((*town, 23, 8), True)
    c.stop()

    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")

    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if (
                f.suffix in (".png", ".json", ".sav")
                and f != seed
                and f.name not in ("loaded.sav", "stop.png")
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
