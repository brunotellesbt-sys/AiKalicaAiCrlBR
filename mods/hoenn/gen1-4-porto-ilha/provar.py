"""Atravessar a divisa da Ilha 5 pela praia e pelo mar no mGBA."""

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


class SeaRun(field["Regional"]):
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
        g = SeaRun(c, rom, battery, folder, field["FIELD"])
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

    def step(direction, expected):
        origin = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if state() != origin:
                break
        assert state() == expected and g.unlocked(), (
            origin,
            direction,
            state(),
            expected,
        )
        return state()

    def warp(n, x, y):
        g.warp((37, n), x, y)
        c.frames(80, 0)
        assert state() == (37, n, x, y) and g.unlocked()
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def coast(side):
        warp(16, 20, 12)
        photo("praia-" + side)
        for x in (21, 22, 23):
            step("R", (37, 16, x, 12))
        photo("ilha-" + side)
        step("R", (37, 52, 0, 12))
        photo("porto-" + side)
        assert not g.surfing()
        step("L", (37, 16, 23, 12))
        photo("volta-" + side)
        warp(52, 0, 25)
        photo("acesso-" + side)
        warp(52, 0, 20)
        photo("curva-" + side)

    g = boot(old, seed)
    coast("antes")
    battery = folder / "antes.sav"
    result["save-antes"] = g.save_continue(battery)
    c.stop()
    g = boot(new, battery)
    c.frames(80, 0)
    assert state() == (37, 52, 0, 20) and g.surfing() and g.unlocked()
    photo("continue")
    step("D", (37, 52, 0, 21))
    coast("depois")

    path = []

    def surf(direction, n, x, y):
        path.append(step(direction, (37, n, x, y)))
        assert g.surfing()

    warp(16, 21, 19)
    for x in range(21, 24):
        if x > 21:
            surf("R", 16, x, 19)
        surf("D", 16, x, 19)
    photo("lateral")
    surf("R", 52, 0, 19)
    photo("lateral-meadow")
    for y in range(20, 29):
        surf("D", 52, 0, y)
        surf("L", 52, 0, y)
        if y == 23:
            photo("descida")
    for x in (1, 2):
        surf("R", 52, x, 28)
    for y in range(29, 32):
        surf("D", 52, 2, y)
    photo("sul")
    for y in range(30, 27, -1):
        surf("U", 52, 2, y)
    for x in (1, 0):
        surf("L", 52, x, 28)
    for y in range(27, 18, -1):
        surf("U", 52, 0, y)
    surf("L", 16, 23, 19)
    photo("chegada")
    result["percurso"] = path
    result["save-depois"] = g.save_continue(folder / "depois.sav")
    c.frames(80, 0)
    assert state() == (37, 16, 23, 19) and g.surfing() and g.unlocked()
    c.stop()
    print(ed, "Porto e canal de Meadow OK", flush=True)
    (folder / "campo.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if (
                f.suffix in (".png", ".json", ".sav")
                and f != seed
                and f.name != "loaded.sav"
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
