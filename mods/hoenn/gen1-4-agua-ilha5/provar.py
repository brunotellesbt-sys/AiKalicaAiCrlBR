"""Conferir a água ao cruzar da costa da Ilha 5 para Sea 300 no mGBA."""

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

    coast = (92, 90, 6, 7)
    sea = (93, 0, 17, 0)
    south = (93, 0, 17, 1)

    def check(tag, expected, fixed):
        assert state() == expected and g.surfing() and g.unlocked()
        photo(tag)
        with Image.open(folder / (tag + ".png")) as im:
            # A coluna x=0 da ilha está dois blocos à direita do avatar.
            y = 8 if expected == sea else 0
            end = 72 if expected == sea else 56
            here = im.crop((144, y, 160, end)).tobytes()
            next_water = im.crop((160, y, 176, end)).tobytes()
            result[tag] = {"local": state(), "agua_igual": here == next_water}
            assert (here == next_water) == fixed, tag

    def cross(tag, fixed):
        g.warp(coast[:2], *coast[2:])
        c.frames(80, 0)
        assert state() == coast and g.surfing() and g.unlocked()
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
        photo("costa-" + tag)
        step("D", sea)
        check("entrada-" + tag, sea, fixed)
        step("D", south)
        check("sul-" + tag, south, fixed)
        step("U", sea)
        check("retorno-" + tag, sea, fixed)
        step("U", coast)
        assert g.surfing()
        photo("volta-" + tag)
        step("D", sea)

    g = boot(old, seed)
    cross("antes", False)
    battery = folder / "antes.sav"
    result["save-antes"] = g.save_continue(battery)
    c.stop()
    g = boot(new, battery)
    c.frames(80, 0)
    check("continue", sea, True)
    # Repetir a mesma partida para alinhar a animação das ondas nas capturas.
    c.stop()
    g = boot(new, seed)
    cross("depois", True)
    result["save-depois"] = g.save_continue(folder / "depois.sav")
    c.frames(80, 0)
    check("reinicio", sea, True)
    c.stop()
    print(ed, "Água da Ilha 5 OK", flush=True)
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
