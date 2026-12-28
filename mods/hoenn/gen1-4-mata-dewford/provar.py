"""Comparar a vista da caverna e a passagem para Dewford no mGBA."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
previous = run_path(str(HERE.parent / "gen1-4-dewford-praia/provar.py"))
field = previous["field"]
ROUTE, TOWN, CAVE = (0, 21), (0, 11), (24, 7)


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def state():
        return (*g.location(), *g.position())

    def shot(name, key, x, y):
        print(ed, tag, name, state(), flush=True)
        assert state() == (*key, x, y) and g.unlocked() and not g.surfing()
        result[tag]["campo"][name] = state()
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / f"{name}-{tag}.png")

    def step(direction):
        start = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if state() != start:
                break

    def boot(path, battery):
        obj = previous["RoofRun"](c, path, battery, folder, field["FIELD"])
        obj.output, obj.inputs, obj.steps, obj.meta = folder, [], [], {}
        obj.fast_text()
        return obj

    result = {}
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    for tag, rom in (("antes", base / name), ("depois", updated / name)):
        result[tag] = dict(sha256=sha256(rom.read_bytes()).hexdigest(), campo={})
        g = boot(rom, seed)
        g.warp(ROUTE, 47, 18)
        step("L")
        shot("caverna", ROUTE, 47, 18)
        step("D")
        shot("limite", ROUTE, 47, 18)
        for _ in range(5):
            step("R")
        shot("mata", ROUTE, 52, 18)
        g.warp(ROUTE, 28, 17)
        c.frames(155, 0)
        shot("encosta", ROUTE, 28, 17)
        g.warp(ROUTE, 64, 19)
        c.frames(155, 0)
        shot("casa", ROUTE, 64, 19)
        step("D")
        c.frames(155, 0)
        shot("cidade", TOWN, 4, 0)
        result[tag]["save"] = g.save_continue(folder / f"{tag}.sav")
        c.frames(80, 0)
        shot("continue", TOWN, 4, 0)
        step("U")
        shot("volta", ROUTE, 64, 19)
        g.warp(ROUTE, 48, 17)
        step("U")
        c.frames(140, 0)
        assert g.location() == CAVE, state()
        shot("entrada", CAVE, *g.position())
        step("D")
        c.frames(140, 0)
        shot("saida", ROUTE, 48, 17)
        c.stop()

    g = boot(updated / name, folder / "antes.sav")
    c.frames(80, 0)
    shot("save-anterior", TOWN, 4, 0)
    step("U")
    shot("retorno", ROUTE, 64, 19)
    c.stop()
    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json") or f.name in ("antes.sav", "depois.sav"):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
