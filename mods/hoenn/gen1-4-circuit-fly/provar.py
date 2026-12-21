"""mGBA. Cruzar a divisa, usar Fly no menu da equipe e desembarcar de balsa."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sea = run_path(str(HERE.parent / "gen1-4-ever-grande/provar.py"))
ROUTE, PIER, STREET = (37, 44), (76, 48), (96, 98)
VISITED = 0x1ACD
A, START, RIGHT, LEFT, UP, DOWN = 1, 8, 16, 32, 64, 128


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    report = {}

    def boot(src, tag):
        nonlocal g, log
        rom = src / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        log = report[tag] = {"sha256": sha256(rom.read_bytes()).hexdigest()}
        g = sea["SeaRun"](c, rom, seed, folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        assert not g.flag(VISITED)
        # Preparação da equipe de teste. ScrCmd_setmonmove, Fly no primeiro slot.
        ctx = 0x030017D0
        c.write32(ctx, 0x100)
        for i, b in enumerate((0x7B, 0, 0, 19, 0, 2)):
            c.write8(ctx + 16 + i, b)
        c.write32(ctx + 8, ctx + 16)
        c.write8(ctx - 4, 1)
        c.write8(ctx - 3, 0)
        c.frames(40, 0)
        # A treinadora na divisa já foi enfrentada.
        flag = 0x879
        addr = c.read32(0x030052CC) + 0x1E30 + flag // 8
        c.write8(addr, c.read8(addr) | (1 << (flag % 8)))

    def photo(name):
        pixels = ctypes.string_at(c.image(), 240 * 160 * 4)
        Image.frombytes("RGBA", (240, 160), pixels).convert("RGB").save(folder / f"{name}.png")
        log[name] = [*g.location(), *g.position(), g.flag(VISITED), g.unlocked()]

    def place(k, x, y):
        g.warp(k, x, y)
        c.frames(180, 0)
        assert g.unlocked() and not g.flag(VISITED)

    def walk(key, xy):
        start = g.position()
        g.press(key, 7, 70)
        if g.position() == start:
            g.press(key, 7, 70)
        assert g.unlocked() and g.position() == xy, (xy, g.position())

    def menu(action):
        sym = sea["SYM"]
        g.press(START, 2, 110)
        count = c.read8(sym["sNumStartMenuActions"])
        items = [c.read8(sym["sCurrentStartMenuActions"] + i) for i in range(count)]
        index = items.index(action)
        for _ in range(count):
            if c.read8(sym["sStartMenuCursorPos"]) == index:
                g.press(A, 2, 140)
                return
            g.press(DOWN, 2, 20)
        raise AssertionError(items)

    def save():
        menu(5)
        g.press(A, 2, 150)
        g.press(A, 2, 700)
        battery = folder / "visita.sav"
        assert c.export_save(os.fsencode(battery))
        c.stop()
        g.boot(battery)
        assert (g.location(), g.position(), g.flag(VISITED)) == (ROUTE, (42, 8), True)
        log["bateria"] = sha256(battery.read_bytes()).hexdigest()

    def fly(tag, enabled):
        menu(1)
        g.press(A, 2, 70)
        g.press(DOWN, 2, 18)
        if enabled:
            photo("equipe")
        g.press(A, 2, 150)
        ptr = c.read32(sea["SYM"]["sJourneyWorldMap"])
        assert ptr and c.read8(ptr + 2059) == 1
        assert c.read16(ptr + 2052) == 107  # Rota 25
        g.press(RIGHT, 2, 48)
        marker = [c.read16(ptr + 2054), c.read8(ptr + 2056), c.read8(ptr + 2057)]
        log["cursor"] = marker
        assert marker == [1224 if enabled else 68, 83, 6], marker
        photo(f"mapa-{tag}")
        g.press(A, 2, 520)
        if enabled:
            assert not c.read32(sea["SYM"]["sJourneyWorldMap"])
            assert g.location() == STREET and g.position() == (14, 11) and g.unlocked()
            photo("pouso")
            walk(DOWN, (14, 12))
            photo("passo")
        else:
            assert c.read32(sea["SYM"]["sJourneyWorldMap"]) == ptr
            assert g.location() == ROUTE and g.position() == (42, 8) and not g.flag(VISITED)
        c.stop()

    def task(func):
        return any(c.read8(p + 4) and c.read32(p) & ~1 == func
                   for p in range(0x03006D3C, 0x03006D3C + 640, 40))

    def ferry_menu():
        for _ in range(22):
            if task(0x0820CBA0):
                c.frames(25, 0)
                return
            g.press(A, 2, 30)
        raise AssertionError("Sem menu de viagem")

    g = log = None
    for tag, src in (("antes", base), ("sem-visita", updated), ("depois", updated)):
        boot(src, tag)
        place(ROUTE, 42, 8)
        if tag != "sem-visita":
            walk(RIGHT, (43, 8))
            assert g.flag(VISITED) == (tag == "depois")
            photo(f"divisa-{tag}")
            walk(LEFT, (42, 8))
        if tag == "depois":
            save()
        fly(tag, tag == "depois")

    boot(updated, "balsa")
    place((76, 41), 16, 13)
    g.press(UP, 2, 15)
    ferry_menu()
    g.press(A, 2, 26)
    ferry_menu()
    for _ in range(4):
        g.press(DOWN, 2, 16)
    photo("pallet")
    g.press(A, 2, 26)
    for _ in range(500):
        if task(0x0820F540):
            c.frames(8, 0)
        elif g.location() == PIER and g.unlocked():
            break
        else:
            g.press(A, 2, 30)
    c.frames(120, 0)
    assert g.location() == PIER and g.position() == (16, 13) and g.unlocked() and g.flag(VISITED)
    photo("terminal")
    c.stop()
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        z.writestr("campo.json", json.dumps(report, indent=2) + "\n")
        for path in sorted(folder.glob("*.png")):
            z.write(path, path.name)
    print(ed, report["depois"]["cursor"], report["depois"]["pouso"], report["balsa"]["terminal"])


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
