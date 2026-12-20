"""Reproduzir o embarque, as divisas e o Continue pelo menu do mGBA."""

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
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def photo(name):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(folder / (name + ".png"))

    def boot(rom, battery):
        g = SeaRun(c, rom, battery, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def state():
        return (*g.location(), *g.position())

    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    trip, atlas, saves = [], [], {}
    rows = run_path(str(HERE / "montar.py"))["cells"]()
    checked = {}
    buffers = []

    def check_grid():
        key = g.location()
        stride = c.read32(0x03002610)
        ptr = c.read32(0x03002618)
        for x, y, _, expected in rows[key]:
            tile = c.read16(ptr + 2 * ((y + 7) * stride + x + 7)) & 0xFFFF
            assert tile == expected, (key, x, y, tile)
        checked["%d.%d" % key] = len(rows[key])

    def step(key, expected=None):
        prev = state()
        for _ in range(2):
            g.press(field["DIR"][key][0], 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if state() != prev:
                break
        assert g.unlocked() and (state() == expected if expected else state() != prev), (
            prev,
            key,
            state(),
            expected,
        )
        trip.append(state())
        if prev[:2] != g.location() and prev[:2] in rows and g.location() in rows:
            check_grid()
            # O contador de buffers temporários não deve crescer com a travessia.
            buffers.append(c.read16(0x02035B3C))
            assert buffers[-1] == 0, buffers

    def pin(y):
        g.press(8, 2, 125)
        actions = [c.read8(0x0203AEA0 + i) for i in range(c.read8(0x0203AEAE))]
        (idx,) = [
            i for i, act in enumerate(actions) if c.read32(0x09091950 + act * 8 + 4) & ~1 == 0x0821E0E8
        ]
        for _ in actions:
            if c.read8(0x0203AE9C) == idx:
                break
            g.press(128, 2, 40)
        g.press(1, 2, 145)
        ptr = c.read32(0x02009A78)
        pos = tuple(c.read8(ptr + i) & 255 for i in (2060, 2061))
        assert pos == (204, y), (state(), pos)
        atlas.append([state(), pos])
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert g.unlocked()

    def save(stem):
        battery = folder / (stem + ".sav")
        was = state()
        saves[stem] = g.save_continue(battery)
        assert state() == was and g.surfing() and g.unlocked()
        return battery

    # A preparação usa um save de teste e Repel. Depois do cais só há comandos de controle.
    g = boot(old, seed)
    g.warp((37, 49), 13, 17)
    c.frames(80, 0)
    c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
    assert state() == (37, 49, 13, 17) and not g.surfing()
    trip.append(state())
    pin(51)
    for y in (18, 19):
        step("D", (37, 49, 13, y))
    for _ in range(9):
        g.press(1, 2, 60)
        if g.surfing() and g.unlocked():
            break
    c.frames(90, 0)
    assert state() == (37, 49, 13, 20) and g.surfing(), state()
    trip.append(state())
    for y in range(21, 26):
        step("D", (37, 49, 13, y))
    step("D", state())
    photo("antes")
    battery = save("antigo")
    c.stop()
    g = boot(new, battery)
    c.frames(80, 0)
    assert state() == (37, 49, 13, 25) and g.unlocked() and g.surfing()
    check_grid()
    photo("continue")
    print(ed, "Continue", state(), flush=True)
    # Atravessar pelas cinco colunas e voltar. A última descida vai até o cruzamento.
    for x in (11, 12, 14, 15, 13):
        while state()[2] != x:
            step("L" if state()[2] > x else "R")
        step("D", (37, 49, x, 26))
        step("D", (90, 66, x - 10, 0))
        if x in (11, 15):
            step("L" if x == 11 else "R", state())
        if x != 13:
            step("U", (37, 49, x, 26))
            step("U", (37, 49, x, 25))
    route = [(90, 66, 3, y) for y in range(1, 40)]
    route += [(91, 6, 3, y) for y in range(21)] + [(91, 6, 2, y) for y in range(20, 25)]
    route += [(91, 49, 2, y) for y in range(7)] + [(91, 52, 4, y) for y in range(3)]
    route += [(91, 64, 25, y) for y in range(23)]
    stops = {
        (90, 66, 3, 10): 54,
        (90, 66, 3, 39): 56,
        (91, 6, 3, 20): 59,
        (91, 49, 2, 1): 60,
        (91, 64, 25, 22): 64,
    }
    for dest in route:
        step("L" if dest == (91, 6, 2, 20) else "D", dest)
        assert g.surfing()
        if dest in stops:
            print(ed, dest, flush=True)
            pin(stops[dest])
        if dest == (90, 66, 3, 10):
            save("canal")
            photo("canal")
        if dest == (90, 66, 3, 20):
            for x in (2, 1, 0):
                step("L", (90, 66, x, 20))
            step("L", (90, 68, 48, 14))
            for x in range(4):
                step("R", (90, 66, x, 20))
    for dest in route[-2::-1] + [(90, 66, 3, 0)]:
        step("R" if dest == (91, 6, 3, 20) else "U", dest)
        assert g.surfing()
    for y in range(26, 16, -1):
        step("U", (37, 49, 13, y))
    assert not g.surfing() and state() == trip[0]
    pin(51)
    c.stop()
    results = {
        "rom": sha256(new.read_bytes()).hexdigest(),
        "origem": sha256(old.read_bytes()).hexdigest(),
        "blocos": checked,
        "buffers": buffers,
        "ida_volta": trip,
        "atlas": atlas,
        "saves": saves,
    }
    (folder / "campo.json").write_text(json.dumps(results, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as z:
        for name in ("antigo.sav", "canal.sav", "campo.json", "antes.png", "continue.png", "canal.png"):
            z.write(folder / name, name)


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
