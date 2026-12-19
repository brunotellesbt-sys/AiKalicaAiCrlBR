"""Partidas novas por controle no mGBA. Reutiliza os trajetos das casas da IA 6."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile

from PIL import Image

KEYS = {0: 0, 1: 2, 8: 8, 16: 64, 32: 128, 64: 32, 128: 16, 256: 1}
# Quadro da lista e primeiro passo de volta ao pai no percurso de GIRL.
WHEN = {2: (5805, 10725), 10: (5839, 10935), 18: (5771, 9647)}
NAMES = ("RED", "LEAF", "BRENDAN", "MAY")


def run(lib, archive, roms, out, ed, home, hero):
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    dest = out / ed / str(home) / NAMES[hero - 1]
    dest.mkdir(exist_ok=True, parents=True)
    save = dest / "jogo.sav"
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    gender = (hero - 1) % 2
    # A gravação antiga escolhia o protagonista independentemente de BOY/GIRL.
    with ZipFile(archive) as z:
        trace = json.loads(z.read(f"casas/{home:02}/{1 if gender else 2}/resultado.json"))
    menu, walk = WHEN[home]
    if not gender:
        menu -= 3
        walk -= 3
    keys = []
    stages = {}

    def snap(tag):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(dest / (tag + ".png"))

    def status():
        b, s = c.read32(0x030052CC), c.read32(0x030052D0)
        mask = c.read16(s + 0xB4)
        return dict(
            pos=[c.read8(b + 4), c.read8(b + 5), c.read16(b), c.read16(b + 2)],
            name=bytes(c.read8(s + i) for i in range(8)).split(b"\xff")[0].hex(),
            gender=c.read8(s + 16),
            hero=c.read8(s + 152),
            home=c.read16(b + 8600 + 2 * 0xF7),
            rods=[c.read16(b + i + 2) ^ mask for i in range(0xF10, 0x1090, 4) if c.read16(b + i) == 710],
            flags=[bool(c.read8(b + 7728 + f // 8) & (1 << (f % 8))) for f in (0xE3, 0x1173)],
        )

    def press(n, b):
        c.frames(n, b)
        keys.append([n, b])

    def mark(tag):
        st = stages[tag] = status()
        print(ed, home, hero, tag, st, hex(c.read32(0x30017D8)), flush=True)

    assert c.start(os.fsencode(rom))
    try:
        for n, l, b in trace["controls"]:
            if n == menu - 34 and not gender:
                b = 0
            if n == menu:
                mark("selecao")
                snap("menu")
                opts = []
                for at in (0x0203B4A8, 0x0203B3A8):
                    raw = bytes(c.read8(at + i) for i in range(32)).split(b"\xff")[0]
                    opts.append("".join(chr(v - 0xBB + 65) for v in raw.split(b"\0")[0]))
                assert opts == list(NAMES[gender::2]), opts
                stages["selecao"]["options"] = opts
                assert stages["selecao"]["gender"] == gender
                if hero >= 3:
                    press(2, 128)
                    press(32, 0)
                if home == 2 and hero == 1:
                    # Mudar a opção e voltar a Red antes de confirmar.
                    for button in (128, 64):
                        press(2, button)
                        press(32, 0)
            if (
                b == 256
                and 8450 <= n <= 8620
                and home == 2
                and hero == 1
                and not (dest / "bolsa.png").exists()
            ):
                snap("bolsa")
            if n == walk:
                for _ in range(12):
                    if not c.read32(0x30017D8):
                        break
                    if _ in (1, 4):
                        snap(f"dialogo-{_}")
                    press(2, 1)
                    press(85, 0)
                mark("professor")
                snap("professor")

            if b == 8 and n > 9000:
                for i in range(20):
                    if not c.read32(0x030017D8):
                        break
                    press(2, 1)
                    press(85, 0)
                assert not c.read32(0x030017D8)
                mark("pai")
                snap("pai")
            press(l, 4 if n == 1500 else KEYS[b])
            if n == 1502:
                assert c.read16(0x04000000) == 0x404
                snap("select")
        assert c.export_save(os.fsencode(save))
        mark("save")

    finally:
        c.stop()
    cold = []
    assert c.start(os.fsencode(rom))
    try:
        assert c.load_save(os.fsencode(save))
        for n, l, b in trace["cold"]:
            if n >= 2450:
                break
            c.frames(l, 4 if n == 1500 else KEYS[b])
            cold.append([l, 4 if n == 1500 else KEYS[b]])
        mark("continue")
        snap("continue")

    finally:
        c.stop()
    report = dict(
        rom=sha256(rom.read_bytes()).hexdigest(),
        save=sha256(save.read_bytes()).hexdigest(),
        steps=stages,
        keys=keys,
        cold=cold,
    )
    (dest / "registro.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
    assert stages["selecao"]["rods"] == []
    assert stages["professor"]["rods"] == [] and not any(stages["professor"]["flags"])
    for k in ("pai", "save", "continue"):
        a = stages[k]
        assert a["gender"] == gender and a["hero"] == hero and a["home"] == home
        assert a["rods"] == [1] and all(a["flags"])
        assert a["name"] == stages["selecao"]["name"] and a["name"]
    assert stages["pai"]["pos"] != stages["professor"]["pos"]
    assert stages["continue"] == stages["save"]


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5], *map(int, sys.argv[6:]))
