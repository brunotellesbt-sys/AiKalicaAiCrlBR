"""Câmeras das duas margens, bloqueios, pesca e Continue com o mGBA."""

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
    town, west, east, island = (0, 11), (0, 21), (0, 22), (76, 58)

    def shot(title):
        print(ed, tag, title, state(), g.surfing(), flush=True)
        checks[title] = [*state(), bool(g.surfing())]
        photo(title + "-" + tag)

    def warp(k, x, y):
        g.warp(k, x, y)
        c.frames(105, 0)
        assert state() == (*k, x, y)

    def step(direction):
        start = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if state() != start:
                break

    def couple():
        return sorted(
            c.read8(p + 8)
            for p in range(0x02001590, 0x02001590 + 16 * 36, 36)
            if c.read8(p) & 1
            and c.read8(p + 9) == 22
            and c.read8(p + 10) == 0
            and c.read8(p + 8) in (8, 9)
        )

    def surf():
        g.press(1, 6, 75)
        g.press(1, 5, 65)
        g.press(1, 5, 350)
        assert g.surfing() and g.unlocked()

    for tag, rom in (("antes", old), ("depois", new)):
        fixed = tag == "depois"
        checks = result["campo-" + tag] = {}

        g = boot(rom, seed)
        warp(town, 18, 16)
        shot("feira")
        assert couple() == ([8, 9] if fixed else [])
        for move in "RRR":
            step(move)
        assert state() == (*east, 1, 16) and couple() == [8, 9], (state(), couple())
        for move in "LL":
            step(move)
        assert state() == (*town, 19, 16)
        if fixed:
            assert couple() == [8, 9]
        warp(east, 4, 16)
        shot("areia")
        warp(east, 3, 16)
        shot("poste")
        warp(east, 5, 16)
        step("D")
        shot("arvores")
        assert state() == (*east, 5, 16 if fixed else 17)
        warp(east, 8, 17)
        assert g.surfing()
        shot("costa")
        step("D")
        shot("recife")
        assert state() == (*east, 8, 17 if fixed else 18) and g.surfing()
        if not fixed:
            checks["save-recife"] = g.save_continue(folder / "recife.sav")
        warp(west, 74, 13)
        shot("pedra")
        warp(west, 78, 8)
        shot("norte")
        warp(west, 76, 15)
        step("R")
        step("R")
        shot("farol")
        assert state() == (*west, 78 if fixed else 76, 15)
        if fixed:
            for move in "RRR":
                step(move)
            assert state() == (*island, 1, 7)
            for move in "LLL":
                step(move)
            assert state() == (*west, 78, 15)
            step("D")
            assert state() == (*west, 78, 15)
        warp(east, 5, 3)
        shot("porto")
        warp(east, 1, 10)
        shot("casa")
        if fixed:
            warp(east, 5, 16)
            for move in "U" * 13:
                step(move)
            assert state() == (*east, 5, 3) and not g.surfing()
            for move in "D" * 13:
                step(move)
            assert state() == (*east, 5, 16) and not g.surfing()
            shot("ponte")
        c.stop()

        for x in (2, 8):
            g = boot(rom, seed)
            warp(east, x, 5)
            step("D")
            assert state() == (*east, x, 5 if fixed else 6) and not g.surfing()
            shot("margem" + str(x))
            if fixed:
                surf()
            shot("surf" + str(x))
            assert state() == (*east, x, 6) and g.surfing() == fixed
            if x == 2:
                battery = folder / (tag + ".sav")
                checks["save"] = g.save_continue(battery)
                c.frames(80, 0)
                assert state() == (*east, 2, 6) and g.surfing() == fixed
                if fixed:
                    for move in "RRRRRR":
                        step(move)
                    assert state() == (*east, 8, 6) and g.surfing()
                    step("U")
                    assert state() == (*east, 8, 5) and not g.surfing()
            c.stop()

            # O atalho da Good Rod é montado só no save de teste.
            g = boot(rom, seed)
            warp(east, x, 5)
            c.write16(c.read32(0x030052CC) + 0x496, 710)
            g.press(4, 4, 125)
            shot("pesca" + str(x))
            fishing = any(
                c.read8(p + 4) and c.read32(p) == 0x08152A09
                for p in range(0x03006D3C, 0x03006D3C + 640, 40)
            )
            assert fishing == fixed, fishing
            c.stop()
        if fixed:
            g = boot(new, folder / "recife.sav")
            c.frames(80, 0)
            shot("retorno")
            assert state() == (*east, 8, 17) and g.surfing()
            step("R")
            assert state() == (*east, 9, 17) and g.surfing()
            c.stop()
            g = boot(new, folder / "antes.sav")
            c.frames(80, 0)
            shot("continue")
            assert state() == (*east, 2, 5) and not g.surfing()
            c.stop()
    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json") or f.name in ("antes.sav", "depois.sav", "recife.sav"):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
