"""Iniciar em Circuit Town pelo menu nativo e percorrer o prédio com botões."""

from pathlib import Path
from zipfile import ZipFile
from runpy import run_path
from PIL import Image
import ctypes, json, os, sys

ROOT = Path(__file__).resolve().parents[3]
sea = run_path(str(ROOT / "mods/hoenn/gen1-4-sea31/provar.py"))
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
    log = {}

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
            assert pos[: len(expected)] == expected and home == 32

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
    for b in [16, 128, 128, 128, 128]:
        press(b)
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
    snap("room", (96, 104, 12, 2))
    walk("llllllddddddlluuuu")
    snap("oak", (96, 104, 4, 4))
    walk("ulllu")
    c.frames(130, 0)
    snap("bloqueio")
    for _ in range(8):
        if not c.read32(0x30017D8):
            break
        press(1, 2, 90)
    snap("volta", (96, 104, 1, 3))
    walk("rrrd")
    talk(32, "prof")
    walk("ddddrrrrru")
    snap("father", (96, 104, 9, 8))
    talk(64, "dad")
    b = c.read32(0x30052CC)
    items = [c.read16(p) for p in range(b + 0xF10, b + 0x1090, 4)]
    log["itens"] = [hex(i) for i in items if i]
    print(log["itens"])
    assert 0x2C6 in items and 0x2C3 in items
    walk("lllllllluuuuuu")
    snap("escada")
    press(64, 14, 220)
    snap("segundo", (96, 103, 1, 2))
    walk("rr")
    press(64, 14, 220)
    snap("primeiro", (96, 102, 3, 2))
    walk("dddddd")
    snap("porta")
    press(128, 14, 220)
    snap("cidade", (96, 98, 5, 11))
    press(64, 14, 220)
    snap("entrada")
    walk("uuuuuu")
    press(64, 14, 220)
    snap("retorno2", (96, 103, 3, 2))
    walk("ll")
    press(64, 14, 220)
    snap("retorno3", (96, 104, 1, 2))
    FireRun = sea["title"]["FireRun"]
    g = FireRun.__new__(FireRun)
    g.c, g.rom, g.folder, g.field_callback = (
        c,
        updated / name,
        path,
        sea["field"]["FIELD"],
    )
    g.save_continue(path / "casa.sav")
    snap("casa-continue", (96, 104, 1, 2))
    c.stop()
    (path / "partida.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*[Path(s).resolve() for s in sys.argv[1:5]], sys.argv[5])
