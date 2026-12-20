"""Baterias antigas no mar e na grama. Passos na praia e retorno ao Surf."""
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
# Câmeras dentro de cada ilha, com um passo livre para ir e voltar.
VIEWS = {
    "90.60": [(27, 12, "L"), (13, 12, "R")],
    "90.62": [(23, 11, "L"), (21, 23, "R")],
    "90.64": [(15, 19, "R")],
    "90.66": [(16, 13, "R"), (11, 27, "L")],
    "91.32": [(22, 12, "L"), (33, 16, "R")],
    "91.63": [(10, 10, "R"), (23, 10, "L")],
    "91.75": [(19, 27, "L")],
    "91.77": [(16, 10, "R")],
    "92.32": [(13, 24, "R")],
    "92.50": [(13, 12, "L"), (11, 25, "L")],
    "92.52": [(18, 15, "R"), (27, 17, "L"), (23, 20, "L"), (22, 16, "D")],
    "93.20": [(9, 11, "R"), (22, 12, "L")],
    "93.21": [(15, 15, "R"), (24, 17, "L"), (25, 20, "L"), (19, 16, "D")],
    "93.22": [(21, 10, "R")],
    "93.34": [(21, 23, "L")],
    "93.39": [(15, 19, "R")],
    "94.10": [(23, 14, "L"), (16, 27, "R")],
    "94.11": [(13, 13, "R"), (24, 13, "R")],
}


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

    def check(tag, x, y, surf, key=(90, 64)):
        actual = (g.location(), g.position(), g.surfing(), g.unlocked())
        print(ed, tag, actual, flush=True)
        g.photo(tag)
        assert actual == (key, (x, y), surf, True)
        log[tag] = actual

    def launch(y):
        g.press(64, 2, 30)
        for _ in range(9):
            g.press(1, 2, 60)
            if g.surfing() and g.unlocked():
                break
        c.frames(90, 0)
        check("surf-" + str(y), 15, y, True)

    g = boot(base, seed)
    warp((90, 64), 15, 17)
    launch(16)
    battery = folder / "mar.sav"
    log["antigo"] = g.save_continue(battery)
    check("salvo", 15, 16, True)
    c.stop()
    g = boot(updated, battery)
    check("retomada", 15, 14, True)
    field["step"](g, "D")
    check("desembarque", 15, 15, False)
    field["step"](g, "D")
    check("grama", 15, 16, False)
    log["novo"] = g.save_continue(folder / "terra.sav")
    check("a-pe", 15, 16, False)
    field["step"](g, "U")
    launch(14)
    c.stop()
    g = boot(base, seed)
    warp((90, 60), 13, 12)
    battery = folder / "moita.sav"
    log["moita"] = g.save_continue(battery)
    c.stop()
    g = boot(updated, battery)
    check("areia", 13, 12, False, (90, 60))
    assert Services(g).native(0x08152138, 20, 19) == 33
    field["step"](g, "L")
    field["step"](g, "R")
    check("volta", 13, 12, False, (90, 60))
    c.stop()

    mod = run_path(str(MOD / "gen1-4-praias-ilhotas/montar.py"))
    from campanha import Campaign
    _, rows = mod["plan"](Campaign((base / name).read_bytes()))
    log["grade"] = rows
    for label, path in (("antes", base), ("depois", updated)):
        g = boot(path, seed)
        for k, cameras in VIEWS.items():
            key = tuple(map(int, k.split(".")))
            for x, y, move in cameras:
                warp(key, x, y)
                tag = f"{label}-{k}-{x}-{y}"
                check(tag, x, y, False, key)
                stride = c.read32(0x03002610)
                ptr = c.read32(0x03002618)
                for a, b, old, new in rows[k]:
                    tile = c.read16(ptr + 2 * ((b + 7) * stride + a + 7)) & 0xFFFF
                    assert tile == (old if label == "antes" else new), (tag, a, b, tile)
                if label == "antes":
                    continue
                land = Services(g).native
                if key in mod["PATCHES"] or key in mod["GROVES"]:
                    for a, b, _, new in rows[k]:
                        behavior = land(0x08152138, a + 7, b + 7)
                        assert (behavior == 2) == (new == mod["GRASS"]), (tag, a, b, behavior)
                if key in mod["PATCHES"]:
                    for behavior, expected in ((2, 1), (33, 0)):
                        assert land(0x081710B0, 256 * key[0] + key[1], behavior, 3) == expected
                if key == (90, 66):
                    assert land(0x08152138, 23, 20) == 2
                to = field["step"](g, move)
                assert not g.surfing()
                assert field["step"](g, field["BACK"][move]) == (x, y)
                assert g.unlocked() and not g.surfing()
                log[tag + "-ida-volta"] = [(x, y), to, g.position()]
        c.stop()
    assert rows.keys() == VIEWS.keys()
    (folder / "campo.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5])
