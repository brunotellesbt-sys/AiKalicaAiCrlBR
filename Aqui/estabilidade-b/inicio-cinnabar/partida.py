"""Partida nova em Cinnabar até a travessia para Lavender, somente com botões."""

from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from PIL import Image
import ctypes, json, os, sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/stability"))
from run import FireRun, FIELD

KEYS = {0: 0, 1: 2, 8: 8, 16: 64, 32: 128, 64: 32, 128: 16, 256: 1}


def run(lib, base, updated, out, ed):
    path = out / ed
    path.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    with ZipFile(ROOT / "Aqui/ia6-kanto/quatro-aberturas/Normal.zip") as z:
        controls = json.loads(z.read("casas/02/1/resultado.json"))["controls"]
    log = {"rom": sha256((updated / name).read_bytes()).hexdigest()}

    def snap(tag, expected=None):
        b = c.read32(0x30052CC)
        pos = (c.read8(b + 4), c.read8(b + 5), c.read16(b), c.read16(b + 2))
        home = c.read16(b + 8600 + 494)
        print(tag, pos, home, flush=True)
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(path / (tag + ".png"))
        log[tag] = dict(map_xy=pos, home=home)
        if expected:
            assert pos[: len(expected)] == expected and home == 33

    def press(b, n=2, d=32):
        c.frames(n, b)
        c.frames(d, 0)

    def walk(seq):
        for b in seq:
            press({"r": 16, "l": 32, "u": 64, "d": 128}[b], 14, 24)

    def talk(b, tag):
        press(b, 2, 18)
        press(1, 2, 80)
        for i in range(50):
            if not c.read32(0x30017D8):
                break
            if i in [0, 4, 9]:
                snap(tag + str(i))
            press(1, 2, 75)
        assert not c.read32(0x30017D8)
        snap(tag + "end")

    # Mesma abertura até surgir a seleção de Kanto.
    for folder, tag in [(base, "antes-menu"), (updated, "menu")]:
        assert c.start(os.fsencode(folder / name))
        for n, l, b in controls:
            if n >= 6011:
                break
            c.frames(l, 4 if n == 1500 else KEYS[b])
        snap(tag)
        if folder == base:
            c.stop()
    # O nome abreviado também deve estar na confirmação. B volta à grade.
    for b in (16, 128, 128, 128, 128):
        press(b)
    press(1, 2, 110)
    snap("circuit")
    press(1, 2, 75)
    press(2, 2, 130)
    snap("retorno")
    for _ in range(5):
        press(128)
    snap("opt")
    press(1, 2, 110)
    snap("confirm")
    for i in range(17):
        press(1, 2, 54)
    for j in range(4):
        press(16, 8, 20)
    for j in range(18):
        press(1, 2, 50)
        if j in (2, 8):
            snap("chegada" if j == 2 else "quarto")
    for n, l, b in controls:
        if 7578 <= n < 8218:
            c.frames(l, KEYS[b])
    snap("room", (96, 53, 10, 2))
    walk("dddddddlllll")
    snap("test", (96, 53, 5, 8))
    for _ in range(5):
        if not c.read32(0x30017D8):
            break
        press(1, 2, 70)
    snap("block", (96, 53, 5, 7))
    walk("luu")
    snap("oak", (96, 53, 4, 5))
    talk(64, "prof")
    walk("ddrrrr")
    snap("father", (96, 53, 8, 7))
    talk(64, "dad")
    b = c.read32(0x30052CC)
    items = [c.read16(p) for p in range(b + 0xF10, b + 0x1090, 4)]
    log["itens"] = [hex(i) for i in items if i]
    assert 0x2C6 in items and 0x2C3 in items
    walk("lllld")
    press(128, 14, 220)
    snap("out", (37, 8, 14, 5))
    g = FireRun.__new__(FireRun)
    g.c, g.rom, g.folder, g.field_callback = c, updated / name, path, FIELD
    press(64, 14, 210)
    snap("back", (96, 53, 4, 8))
    log["save"] = g.save_continue(path / "new.sav")
    snap("reopen", (96, 53, 4, 8))
    press(128, 14, 210)
    snap("out2", (37, 8, 14, 5))
    walk("rrrdrrrr")
    snap("east")
    walk("dddddd")
    snap("south")
    walk("llllllllll")
    snap("coast")
    walk("dddllll")
    snap("pier", (37, 8, 7, 15))
    press(64, 14, 210)
    snap("port", (76, 47, 11, 14))
    walk("uurrrr")
    press(16, 2, 18)
    snap("sailor", (76, 47, 15, 12))
    for i in range(11):
        press(1, 2, 110)
        if i in (1, 6, 7):
            snap("boat" + str(i))
    c.frames(240, 0)
    snap("lavender", (76, 45, 16, 13))
    assert g.unlocked()
    c.stop()
    (path / "partida.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*[Path(s).resolve() for s in sys.argv[1:5]], sys.argv[5])
