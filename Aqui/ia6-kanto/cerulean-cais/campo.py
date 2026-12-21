"""Cerulean Port no mGBA."""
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


def run(lib, base, updated, out, ed, previous, prior):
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

    key = (37, 44)
    log["passos"] = []

    def ship():
        found = []
        for i in range(16):
            p = 0x02001590 + i * 36
            if c.read16(p) & 1 and c.read16(p + 8) == 0x2C0E and c.read8(p + 10) == 37:
                found.append([c.read16(p + 4), c.read8(p + 6), c.read8(p + 24) & 15,
                              c.read16(p + 16)-7, c.read16(p + 18)-7])
        return found

    def photo(tag, pos, surf, direction=None):
        assert g.location() == key and g.position() == pos and g.surfing() == surf and g.unlocked()
        if direction:
            assert ship() == [[344, direction+6, direction, 68, 13]], (tag, ship())
        log[tag] = [pos, surf, ship()]
        g.photo(tag)
        print(ed, tag, pos, surf, ship(), flush=True)

    def step(direction, x, y, surf=True):
        prev = g.position()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 45)
            if not g.unlocked():
                g.resume_walk()
            if g.position() != prev:
                break
        assert g.location() == key and g.position() == (x, y) and g.unlocked() and g.surfing() == surf, (
            prev, direction, g.location(), g.position(), g.surfing(), (x, y), surf
        )
        log["passos"].append([direction, x, y, surf])

    log["revisao_anterior"] = sha256((prior / name).read_bytes()).hexdigest()
    # Mesma bateria e mesmo número de quadros para comparar as ondas.
    for tag, rom in (("anterior", prior), ("atual", updated)):
        g = boot(rom, seed)
        for area, x, y, surf in (("norte", 60, 5, False), ("rocha", 68, 10, True),
                                 ("grama", 60, 12, False), ("cerca", 47, 15, True)):
            warp(key, x, y)
            photo(tag+"-"+area, (x, y), surf)
        c.stop()

    log["primeira_versao"] = sha256((previous / name).read_bytes()).hexdigest()
    for tag, rom, direction in (("antes", base, 3), ("inicial", previous, 4), ("depois", updated, 4)):
        g = boot(rom, seed)
        warp(key, 67, 10)
        photo(tag+"-porto", (67, 10), False, direction)
        for x in range(66, 63, -1):
            step("L", x, 10, False)
        for y in range(11, 16):
            step("D", 64, y, False)
        step("R", 65, 15, False)
        photo(tag+"-cais", (65, 15), False, direction)
        g.save_continue(folder / (tag+".sav"))
        for y in range(14, 9, -1):
            step("U", 65, y, False)
        step("R", 66, 10, False)
        step("R", 67, 10, False)
        if tag == "inicial":
            warp(key, 47, 15)
            photo("inicial-oeste", (47, 15), True)
            warp(key, 71, 12)
            photo("inicial-proa", (71, 12), True, 4)
            g.save_continue(folder / "proa.sav")
            c.stop()
            continue
        if tag == "antes":
            warp(key, 47, 15)
            photo(tag+"-oeste", (47, 15), True)
            step("D", 47, 16)
            step("D", 47, 17)
            g.save_continue(folder / "pedra.sav")
            c.stop()
            continue

        warp(key, 47, 15)
        photo(tag+"-oeste", (47, 15), True)
        step("D", 47, 16)
        step("D", 47, 16)
        step("U", 47, 15)
        warp(key, 41, 16)
        step("D", 41, 16)
        step("R", 42, 16)
        step("D", 42, 16)
        warp(key, 69, 10)
        step("R", 69, 10)
        step("D", 69, 10)
        step("U", 69, 9)
        step("R", 70, 9)
        step("R", 70, 9)
        step("D", 70, 9)
        step("U", 70, 8)
        step("R", 70, 8)
        photo("encosta", (70, 8), True, 4)
        warp(key, 66, 14)
        step("U", 66, 14)
        for x in range(67, 70):
            step("R", x, 14)
        step("R", 69, 14)
        step("U", 69, 14)
        step("D", 69, 15)
        step("R", 70, 15)
        step("U", 70, 15)
        step("R", 70, 15)
        photo("proa", (70, 15), True, 4)
        step("L", 69, 15)
        step("U", 69, 14)
        for x in range(68, 65, -1):
            step("L", x, 14)
        step("L", 65, 14, False)
        c.stop()

    for old in ("antes", "depois"):
        g = boot(updated, folder / (old+".sav"))
        photo("continue-"+old, (65, 15), False, 4)
        step("U", 65, 14, False)
        step("D", 65, 15, False)
        c.stop()
    g = boot(updated, folder / "pedra.sav")
    photo("continue-pedra", (47, 16), True)
    step("D", 47, 16)
    step("U", 47, 15)
    c.stop()
    g = boot(updated, folder / "proa.sav")
    photo("continue-proa", (70, 15), True, 4)
    step("R", 70, 15)
    step("L", 69, 15)
    c.stop()
    (folder / "campo.json").write_text(json.dumps(log, indent=2)+"\n")


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5],
        Path(sys.argv[6]).resolve(), Path(sys.argv[7]).resolve())
