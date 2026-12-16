"""Mosaicos para revisão visual. A câmera não integra os testes de caminhada."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from triagem import ROMS
from voltas import MANIFEST, OUT, SEED, Cart, Run, capture, place_outside, rows


def full(g, key, w, h):
    # Mesmo recorte da câmera de plantas-235. Evitar as casas que iniciam
    # deslocamento automático, como as quedas de Meteor Falls.
    panel = Image.new("RGB", (16 * w, 16 * h))

    def frame(u, v):
        for dy in (0, 1, -1):
            if not 0 <= v + dy < h:
                continue
            try:
                place_outside(g, key, u, v + dy)
            except AssertionError:
                if not g.unlocked():
                    raise
                continue
            g.c.frames(200 if (u, v) == (6, 4) else 40, 0)
            if g.unlocked() and g.location() == key and g.position() == (u, v + dy):
                return capture(g.c), v + dy
        raise ValueError((key, u, v))

    for y in range(0, h, 8):
        for x in range(0, w, 12):
            u = min(w - 1, x + 6)
            # O centro em (18,4) desaba em Granite Cave.
            if key == (24, 8) and (u, y) == (18, 0):
                u = 17
            screen, v = frame(u, min(h - 1, y + 4))
            left, top = 112 + 16 * (x - u), 72 + 16 * (y - v)
            assert top >= 0 and top + 16 * min(8, h - y) <= 160
            crop = screen.crop((left, top, left + 192, top + 128))
            other, v2 = frame(u - 3, v)
            offset = 16 * (v - v2)
            crop.paste(
                other.crop((152, 48 + offset, 184, 104 + offset)),
                (104 - left, 48 - top),
            )
            panel.paste(crop, (x * 16, y * 16))
    return panel


def cameras(ed, lib, output, *selection):
    dest = Path(output) / ed / "mapas"
    dest.mkdir(parents=True, exist_ok=True)
    rom = (ROMS / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    seed = SEED / f"{ed.lower()}-24-insignias.sav"
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    cart = Cart(rom.read_bytes())
    assert (
        sha256(cart.data).hexdigest()
        == json.loads(MANIFEST.read_bytes())[ed]["rom_sha256"]
    )
    with TemporaryDirectory() as td:
        g = Run(core, rom, seed, Path(td), 0x081A7A31)
        try:
            # Suprimir abordagens nas âncoras da câmera, em sessão separada.
            for byte in range(0x500 // 8, (0x500 + 1760) // 8):
                core.write8(core.read32(0x030052CC) + 0x1E30 + byte, 255)
            for row in rows(OUT / "mapas.tsv"):
                key = int(row["grupo"]), int(row["numero"])
                if selection and f"{key[0]}-{key[1]}" not in selection:
                    continue
                if key not in ((24, 2), (24, 8), (98, 11), (98, 14)) and (
                    not row["id_ia4"] or row["saltos"] == "0"
                ):
                    continue
                w, h, *_ = cart.room(key)
                print(key, w, h, flush=True)
                full(g, key, w, h).save(dest / f"{key[0]}-{key[1]}.png")
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    cameras(*sys.argv[1:])
