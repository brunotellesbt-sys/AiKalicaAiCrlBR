"""B2 no mGBA. Preparar os inícios, jogar as transições e ler o estado do Atlas."""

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
from validate_atlas_approved_routes import capture_atlas

ROAD, HOUSE, PIER, PALLET = (37, 44), (62, 0), (76, 48), (76, 41)
TOWN, ROUTE = 1224, 107


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    report = {}

    def state():
        return g.location(), g.position(), g.unlocked()

    def photo(name):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(folder / f"{name}-{phase}.png")
        log[name] = [*state(), c.read8(0x02035B34)]

    def place(x, y):
        g.warp(ROAD, x, y)
        c.frames(180, 0)
        assert state() == (ROAD, (x, y), True), state()

    def step(key, map_id, xy, wait=98):
        previous = state()
        g.press(key, 2, 18)
        if state() == previous:
            g.press(key, 7, wait)
        else:
            c.frames(wait + 7, 0)
        assert state() == (map_id, xy, True), (key, xy, state())

    def atlas(tag, point, x, other=None):
        start = state()

        def check(name, zoom, selected, cursor):
            p = c.read32(sea["SYM"]["sJourneyWorldMap"])
            assert p
            values = [c.read16(p + 2052), c.read16(p + 2054),
                      *(c.read8(p + i) for i in (2056, 2057, 2060, 2061, 2062))]
            if phase == "depois":
                assert values == [point, selected, cursor, 6, x, 6, zoom], (tag, name, values)
            photo(tag + "-" + name)
            log[tag + "-" + name] = values

        def picture(name):
            check(name, int(name == "atlas-2x"), point, x)

        capture_atlas(dict(lib=c, s=sea["SYM"], press=lambda k: g.press(k, 2, 40),
                           step=lambda n: c.frames(n, 0), picture=picture))
        if other is not None:
            for zoom in (1, 0):
                key, shift = (32, -3) if point == TOWN else (16, 3)
                g.press(key, 2, 40)
                check(f"cursor-{zoom+1}x", zoom, other, x + shift)
                g.press(4, 2, 40)
                check(f"select-{zoom+1}x", zoom, point, x)
                if zoom:
                    g.press(256, 2, 50)
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert not c.read32(sea["SYM"]["sJourneyWorldMap"]) and state() == start, state()

    def save(tag):
        start = state()
        sym = sea["SYM"]
        g.press(8, 2, 110)
        count = c.read8(sym["sNumStartMenuActions"])
        actions = [c.read8(sym["sCurrentStartMenuActions"] + i) for i in range(count)]
        index, = [i for i, action in enumerate(actions)
                  if c.read32(sym["sStartMenuItems"] + action * 8 + 4) & ~1 == 0x0821DF28]
        for _ in range(count):
            if c.read8(sym["sStartMenuCursorPos"]) == index:
                break
            g.press(128, 2, 20)
        assert c.read8(sym["sStartMenuCursorPos"]) == index
        g.press(1, 2, 120)
        photo(tag + "-save")
        g.press(1, 2, 150)
        g.press(1, 2, 700)
        battery = folder / f"{tag}-{phase}.sav"
        assert c.export_save(os.fsencode(battery))
        c.stop()
        g.boot(battery)
        assert state() == start, (start, state())
        photo(tag + "-continue")
        log[tag + "-bateria"] = sha256(battery.read_bytes()).hexdigest()

    def task(func):
        return any(c.read8(p + 4) and c.read32(p) & ~1 == func
                   for p in range(0x03006D3C, 0x03006D3C + 640, 40))

    def menu():
        for _ in range(22):
            if task(0x0820CBA0):
                c.frames(25, 0)
                return
            g.press(1, 2, 30)
        raise AssertionError(("Sem menu", state()))

    def ferry(tag, index, target):
        g.press(64, 2, 15)
        menu()
        g.press(1, 2, 26)  # Kanto
        menu()
        for _ in range(index):
            g.press(128, 2, 16)
        photo(tag + "-menu")
        g.press(1, 2, 26)
        seen = 0
        for _ in range(500):
            if task(0x0820F540):
                seen += 1
                if seen == 6:
                    photo(tag + "-viagem")
                c.frames(8, 0)
            elif g.location() == target and g.unlocked():
                break
            else:
                g.press(1, 2, 30)
        assert seen >= 5 and state() == (target, (16, 13), True), (seen, state())
        log[tag + "-animacao"] = seen
        c.frames(120, 0)
        photo(tag + "-chegada")

    for phase, src in (("antes", base), ("depois", updated)):
        rom = src / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        log = report[phase] = {"sha256": sha256(rom.read_bytes()).hexdigest()}
        g = sea["SeaRun"](c, rom.resolve(), seed, folder, sea["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        # Na bateria de ensaio, marcar a treinadora que olha para a passagem como vencida.
        flag = 0x500 + 0x379
        address = c.read32(0x030052CC) + 0x1E30 + flag // 8
        c.write8(address, c.read8(address) | 1 << (flag % 8))
        place(42, 8)
        for direction, x, tag, point, gps, opposite in (
            (16, 43, "leste", TOWN, 83, ROUTE),
            (32, 42, "oeste", ROUTE, 80, TOWN)
        ):
            step(direction, ROAD, (x, 8))
            photo(tag)
            assert (log[tag][-1] != 255) == (phase == "depois")
            c.frames(200, 0)
            save(tag)
            atlas(tag, point, gps, opposite)
        step(64, ROAD, (42, 7))
        assert c.read8(0x02035B34) == 255
        place(51, 5)
        step(64, HOUSE, (7, 9), 180)
        atlas("casa", TOWN, 83)
        step(128, ROAD, (51, 5), 148)
        photo("saida-casa")
        place(64, 10)
        step(64, PIER, (11, 14), 180)
        atlas("porto", TOWN, 83)
        step(128, ROAD, (64, 10), 148)
        photo("saida-porto")
        step(64, PIER, (11, 14), 180)
        for x in range(12, 17):
            step(16, PIER, (x, 14), 35)
        step(64, PIER, (16, 13), 35)
        ferry("ida", 2, PALLET)
        ferry("volta", 4, PIER)
        atlas("volta", TOWN, 83)
        for x in range(15, 11, -1):
            step(32, PIER, (x, 13), 35)
        step(128, PIER, (12, 14), 35)
        step(128, ROAD, (64, 10), 148)
        photo("volta-cais")
        c.stop()
        if phase == "depois":
            g.boot(folder / "leste-antes.sav")
            assert state() == (ROAD, (43, 8), True), state()
            atlas("antiga", TOWN, 83)
            c.stop()
        print(ed, phase, log["sha256"], flush=True)
    (folder / "campo.json").write_text(json.dumps(report, indent=2) + "\n")
    with ZipFile(out / f"{ed}.zip", "w", ZIP_DEFLATED) as z:
        for p in sorted(folder.iterdir()):
            if p.suffix in (".png", ".json") or p.name in ("leste-antes.sav", "leste-depois.sav"):
                z.write(p, p.name)


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
