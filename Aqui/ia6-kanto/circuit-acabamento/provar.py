"""Mesmo enquadramento no mGBA para as fachadas e a sala de Circuit Town."""

from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from runpy import run_path
import ctypes
import json
import os
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
start = run_path(str(ROOT / "Aqui/ia6-kanto/circuit-inicio/partida.py"))
sea = start["sea"]


def run(lib, base, updated, out, ed):
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = {}
    battery = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        battery.write_bytes(z.read("A/lilycove.sav"))
    with ZipFile(ROOT / "Aqui/ia6-kanto/quatro-aberturas/Normal.zip") as z:
        controls = json.loads(z.read("casas/02/1/resultado.json"))["controls"]

    def press(key, wait=32, hold=2):
        c.frames(hold, key)
        c.frames(wait, 0)

    def photo(tag, expected):
        b = c.read32(0x030052CC)
        pos = (c.read8(b + 4), c.read8(b + 5), c.read16(b), c.read16(b + 2))
        print(label, tag, pos, flush=True)
        key = label + "-" + tag
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (key + ".png"))
        assert pos == expected
        log[key] = pos

    for label, source in [("antes", base), ("depois", updated)]:
        rom = source / name
        log[label] = sha256(rom.read_bytes()).hexdigest()
        g = sea["SeaRun"](c, rom, battery, folder, sea["field"]["FIELD"])
        for tag, x, y in [("oeste", 7, 11), ("leste", 28, 11), ("centro", 17, 7)]:
            g.warp((96, 98), x, y)
            c.frames(70, 0)
            photo(tag, (96, 98, x, y))
        c.stop()
        # Abrir uma partida real de Circuit, antes do primeiro inicial.
        assert c.start(os.fsencode(rom))
        for n, l, b in controls:
            if n >= 6011:
                break
            c.frames(l, 4 if n == 1500 else start["KEYS"][b])
        for b in (16, 128, 128, 128, 128):
            press(b)
        press(1, 110)
        for _ in range(17):
            press(1, 54)
        for _ in range(4):
            press(16, 20, 8)
        for _ in range(18):
            press(1, 50)
        for n, l, b in controls:
            if 7578 <= n < 8218:
                c.frames(l, start["KEYS"][b])
        for key in [32] * 6 + [128] * 3:
            press(key, 24, 14)
        photo("sala", (96, 104, 6, 5))
        if label == "depois":
            for key in (64, 64, 16, 16):
                press(key, 24, 14)
            press(16, 18)
            press(1, 80)
            for _ in range(4):
                press(1, 75)
            photo("iniciais", (96, 104, 8, 3))
        c.stop()
    (folder / "resultado.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*[Path(s).resolve() for s in sys.argv[1:5]], sys.argv[5])
