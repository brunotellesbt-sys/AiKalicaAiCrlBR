"""Câmeras de porto, treinadora, embarque e travessia no mGBA."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOD = ROOT / "mods/hoenn"
sea = run_path(str(MOD / "gen1-4-sea31/provar.py"))
field = sea["field"]
sys.path.insert(0, str(MOD / "gen1-4-dewford-ivs"))
from test_services import Services


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {"roms": [sha256((d / name).read_bytes()).hexdigest() for d in (base, updated)]}

    def boot(path, battery):
        game = sea["SeaRun"](c, (path / name).resolve(), battery.resolve(), folder, field["FIELD"])
        game.output, game.inputs, game.steps, game.meta = folder, [], [], {}
        game.fast_text()
        c.frames(70, 0)
        return game

    def warp(key, x, y):
        g.warp(key, x, y)
        c.frames(70, 0)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
        assert g.unlocked() and g.location() == key and g.position() == (x, y)

    mod = run_path(str(MOD / "gen1-4-acabamento-portos/montar.py"))
    port, path, canyon = mod["PORT"], mod["PATH"], mod["CANYON"]
    log["passos"] = []

    def state():
        return (*g.location(), *g.position())

    def check(tag, expected, surf=True):
        print(ed, tag, state(), g.surfing(), flush=True)
        g.photo(tag)
        assert state() == expected and g.surfing() == surf and g.unlocked()
        log[tag] = [state(), surf]

    def step(key, expected, surf=True):
        prev = state()
        for _ in range(2):
            g.press(field["DIR"][key][0], 7, 47)
            if not g.unlocked():
                g.resume_walk()
            if state() != prev:
                break
        assert g.unlocked() and state() == expected and g.surfing() == surf, (
            prev, key, state(), expected, g.surfing()
        )
        if prev[:2] != g.location():
            assert c.read16(0x02035B3C) == 0
        log["passos"].append([key, state(), surf])

    def resume(tag):
        battery = folder / (tag + ".sav")
        was = state()
        log[tag + "-save"] = g.save_continue(battery)
        assert state() == was and g.surfing() and g.unlocked()
        c.stop()
        return boot(updated, battery)

    def trainer():
        for p in range(0x02001590, 0x02001590 + 16*36, 36):
            if c.read8(p) & 1 and tuple(c.read8(p+i) for i in (8, 9, 10)) == (1, 59, 37):
                return (c.read16(p+16)-7, c.read16(p+18)-7)
        raise AssertionError("Treinadora ausente")

    for version, rom in (("antes", base), ("depois", updated)):
        g = boot(rom, seed)
        for key, (x, y) in mod["PORTS"].items():
            if key == (37, 15):
                # Completar a despedida do rival antes de preparar a câmera.
                g.warp((76, 53), 11, 13)
                for _ in range(2):
                    g.press(128, 12, 265)
                    if g.location() == key:
                        break
                g.press(1, 2, 145)
                g.chat()
                c.frames(90, 0)
            print(version, key, flush=True)
            warp(key, x-1, y+1)
            g.photo("%s-%d.%d" % (version, *key))
        for x, y in ((10, 5), (16, 10), (19, 8), (21, 4)):
            warp(canyon, x, y)
            check(f"{version}-costa-{x}", (*canyon, x, y), x >= 19)
            if x == 10:
                assert trainer() == ((12, 6) if version == "antes" else (9, 6))
        c.stop()

    g = boot(base, seed)
    warp(canyon, 13, 7)
    assert trainer() == (12, 6)
    g = resume("sete")
    check("continue-sete", (*canyon, 13, 7))
    assert trainer() == (9, 6), trainer()
    g = resume("sete-novo")
    check("reaberto-sete", (*canyon, 13, 7))
    assert trainer() == (9, 6)
    step("D", (*canyon, 13, 8))
    for x in range(13, 23):
        if x > 13:
            step("R", (*canyon, x, 8))
        step("D", (*canyon, x, 8))
    step("R", (*canyon, 22, 8))
    check("fim-da-encosta", (*canyon, 22, 8))
    c.stop()

    g = boot(updated, seed)
    # Somente na bateria descartável do percurso a pé. O treinador de y=76
    # pode virar para oeste e iniciar uma luta durante a medição.
    Services(g).native(0x080B7850, 0x524)
    assert Services(g).native(0x080B7680, 0x08384FC5) & 1
    warp(path, 7, 75)
    for y in range(76, 83):
        step("D", (*path, 7, y), False)
        if y == 78:
            check("ponte", (*path, 7, y), False)
    for y in range(81, 74, -1):
        step("U", (*path, 7, y), False)
    check("a-pe", (*path, 7, 75), False)
    c.stop()

    g = boot(base, seed)
    warp(port, 15, 28)
    check("antes-seis", (*port, 15, 28))
    g = resume("seis")
    check("continue-seis", (*port, 15, 28))
    route = [(*port, 15, 28)]
    moves = []
    for key, n in (("D", 10), ("R", 29), ("U", 15), ("R", 1), ("U", 8),
                   ("L", 1), ("U", 12), ("R", 40)):
        for _ in range(n):
            group, number, x, y = route[-1]
            x += (key == "R") - (key == "L")
            y += (key == "D") - (key == "U")
            if (group, number, x) == (*port, 24):
                group, number, x, y = (*path, 0, y + 40)
            if (group, number, x) == (*path, 56):
                group, number, x, y = 95, 95, 0, y - 31
            route.append((group, number, x, y))
            moves.append(key)
    for i, key in enumerate(moves, 1):
        step(key, route[i])
        if i == 10:
            g = resume("seis-novo")
            check("reaberto-seis", route[i])
        if i in (3, 10, 18, 19, 25, 30, 39, 76, 81, 95, 111, 112, 116):
            check(f"ida-{i:03d}", route[i])
    check("rota-72", (95, 95, 4, 12))
    for i in reversed(range(len(moves))):
        step({"D":"U", "R":"L", "L":"R", "U":"D"}[moves[i]], route[i])
        if i in (112, 111, 76, 30, 25, 19, 18, 0):
            check(f"volta-{i:03d}", route[i])
    for x in (14, 13, 12):
        step("L", (*port, x, 28), x != 12)
    check("desembarque", (*port, 12, 28), False)
    g.press(16, 2, 30)
    for _ in range(9):
        g.press(1, 2, 60)
        if g.surfing() and g.unlocked():
            break
    c.frames(90, 0)
    check("embarque", (*port, 13, 28))
    (folder / "campo.json").write_text(json.dumps(log, indent=2) + "\n")
    c.stop()


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
