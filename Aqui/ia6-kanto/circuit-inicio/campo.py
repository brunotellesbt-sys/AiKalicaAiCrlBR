"""Pontos preparados no mGBA com a mesma bateria e a mesma câmera."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOD = ROOT / "mods/hoenn"
LAYER = MOD / "gen1-4-ilhotas-surf"
sea = run_path(str(MOD / "gen1-4-sea31/provar.py"))
field = sea["field"]
sys.path.insert(0, str(MOD / "gen1-4-dewford-ivs"))
from test_services import Services

VIEWS = [
    ("canal26", (96, 9), 33, 62),
    ("canal97", (96, 12), 48, 36),
    ("hoenn", (93, 9), 13, 28),
    ("pesca", (90, 39), 14, 21),
    ("pesca2", (91, 86), 9, 16),
    ("terceiro", (96, 104), 4, 4),
]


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
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {
        "roms": [sha256((d / name).read_bytes()).hexdigest() for d in (base, updated)]
    }

    def boot(path, battery):
        g = sea["SeaRun"](
            c, (path / name).resolve(), battery.resolve(), folder, field["FIELD"]
        )
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(70, 0)
        return g

    def warp(key, x, y):
        g.warp(key, x, y)
        c.frames(70, 0)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
        assert g.unlocked() and g.location() == key and g.position() == (x, y), (
            key,
            g.position(),
        )

    def photo(label):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (label + ".png"))
        log[label] = [g.location(), g.position(), g.surfing()]

    for label, path in (("antes", base), ("depois", updated)):
        g = boot(path, seed)
        for tag, k, x, y in VIEWS:
            print(label, tag, flush=True)
            warp(k, x, y)
            photo(label + "-" + tag)
        c.stop()

    # A segunda entrada do terceiro piso existe só com a origem 32.
    assert log["antes-terceiro"] == log["depois-terceiro"]
    g = boot(updated, seed)
    warp((90, 39), 14, 21)
    native = Services(g).native
    addr = c.read32(0x030052CC)
    log["flags"] = {}
    for tid in range(1967, 1973):
        p = native(0x0816FFB0, tid)
        assert p == 0x0922A394 + 52 * (tid - 1903)
        assert not native(0x080B77E0, tid)
        native(0x080B7850, tid)
        flag = 0x1058 + tid - 1967
        assert native(0x080B77E0, tid) and c.read8(addr + 0x1E30 + flag // 8) & (
            1 << (flag % 8)
        )
        assert not native(0x080B77E0, 1966)
        native(0x080B78C0, tid)
        assert not native(0x080B77E0, tid)
        log["flags"][tid] = [hex(p), hex(flag)]
    g.press(32, 12, 45)
    for i in range(360):
        c.frames(42, 0)
        if i == 2:
            photo("dialogo")
        if i == 10:
            print("Batalha", c.read16(0x0200081A), g.position(), flush=True)
            assert c.read16(0x0200081A) == 1967 and c.read32(0x020000C8) & 8
            photo("duelo")
        if i == 19:
            c.frames(3, 128)
            c.frames(4, 0)
        c.frames(6, 1)
        if i > 20 and g.unlocked():
            break
    c.frames(42, 0)
    print("Fim", i, g.unlocked(), g.position(), flush=True)
    photo("retorno")
    assert g.unlocked() and not g.surfing() and native(0x080B77E0, 1967)
    assert not native(0x080B77E0, 1968)
    save = folder / "pesca.sav"
    g.save_continue(save)
    c.stop()
    g = boot(updated, save)
    assert Services(g).native(0x080B77E0, 1967)
    photo("vitoria")
    c.stop()

    # Bateria salva com a areia anterior e a mesma câmera.
    g = boot(base, seed)
    warp((96, 9), 33, 62)
    g.save_continue(save)
    c.stop()
    g = boot(updated, save)
    assert g.position() == (33, 62)
    photo("continue")
    c.stop()
    (folder / "campo.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*[Path(s).resolve() for s in sys.argv[1:5]], sys.argv[5])
