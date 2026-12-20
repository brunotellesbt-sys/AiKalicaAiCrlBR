"""Comparação de Six Island, Water Path e Atlas com baterias do #324."""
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
    port, path = mod["PORT"], mod["PATH"]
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

    def pin(tag, expected):
        g.press(8, 2, 125)
        actions = [c.read8(0x0203AEA0 + i) for i in range(c.read8(0x0203AEAE))]
        (idx,) = [
            i
            for i, act in enumerate(actions)
            if c.read32(0x09091950 + act * 8 + 4) & ~1 == 0x0821E0E8
        ]
        for _ in actions:
            if c.read8(0x0203AE9C) == idx:
                break
            g.press(128, 2, 40)
        g.press(1, 2, 145)
        ptr = c.read32(0x02009A78)
        pos = tuple(c.read8(ptr + i) & 255 for i in (2060, 2061))
        cursor = tuple(c.read8(ptr + i) & 255 for i in (2056, 2057))
        assert pos == cursor == expected, (tag, pos, cursor, expected)
        log["atlas"][tag] = [state(), pos, c.read16(ptr + 2054)]
        g.photo(tag + "-1x")
        g.press(256, 2, 89)
        g.photo(tag + "-2x")
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert g.unlocked()

    log["atlas"] = {}
    for tag, rom in (("antes", base), ("depois", updated)):
        g = boot(rom, seed)
        # Evitar que a luta de um treinador interrompa a comparação.
        Services(g).native(0x080B7850, 0x524)
        warp(port, 15, 28)
        check(tag + "-porto", (*port, 15, 28))
        if tag == "antes":
            for y in range(29, 39):
                step("D", (*port, 15, y))
            g.save_continue(folder / "sul.sav")
        warp(path, 7, 75)
        for y in range(76, 83):
            step("D", (*path, 7, y), False)
            if y == 78:
                check(tag + "-trilha", (*path, 7, y), False)
                if tag == "antes":
                    g.save_continue(folder / "terra.sav")
        for y in range(81, 74, -1):
            step("U", (*path, 7, y), False)
        warp(path, 13, 78)
        check(tag + "-costa", (*path, 13, 78))
        if tag == "antes":
            for x in range(12, 7, -1):
                step("L", (*path, x, 78))
            g.save_continue(folder / "ponte.sav")
            for x in range(7, 4, -1):
                step("L", (*path, x, 78))
            g.save_continue(folder / "canal.sav")
        else:
            step("L", (*path, 12, 78))
            step("L", (*path, 12, 78))
        warp(path, 23, 43)
        pin(tag + "-atlas", (198, 97))
        if tag == "depois":
            for x in range(24, 56):
                step("R", (*path, x, 43))
            step("R", (95, 95, 0, 12))
            step("R", (95, 95, 1, 12))
            pin("rota-72", (203, 97))
            step("L", (95, 95, 0, 12))
            for x in reversed(range(23, 56)):
                step("L", (*path, x, 43))
        c.stop()

    for tag, pos, surf in (("sul", (*port, 15, 28), True),
                           ("ponte", (*path, 13, 78), True),
                           ("canal", (*path, 13, 78), True),
                           ("terra", (*path, 7, 78), False)):
        g = boot(updated, folder / (tag + ".sav"))
        check("continue-" + tag, pos, surf)
        step("R" if surf and tag != "sul" else "U",
             (*pos[:2], pos[2]+1, pos[3]) if surf and tag != "sul"
             else (*pos[:3], pos[3]-1), surf)
        c.stop()
    (folder / "campo.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
