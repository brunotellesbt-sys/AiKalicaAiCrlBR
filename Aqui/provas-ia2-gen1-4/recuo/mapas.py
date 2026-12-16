"""Capturas das quatro áreas completas, separadas dos percursos de aceitação."""

import ctypes
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "alerta-234"))
from panorama import place, play, panorama


def camera(g, room, center):
    x, y = center
    if room == (0, 38):
        for flag in (0x500 + 0xEE, 0x500 + 0x1F8, 0x500 + 0x1F9):
            at = g.c.read32(0x030052CC) + 0x1E30 + flag // 8
            g.c.write8(at, g.c.read8(at) | (1 << (flag % 8)))
    if x <= 127:
        place(g, room, center)
        return
    # O script de warp lê x como byte com sinal. Partir da última coluna
    # admitida, chegar ao corredor e caminhar até a outra câmera.
    g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
    if y == 4:
        place(g, room, (127, y))
        keys = [16] * (x - 127)
    else:
        place(g, room, (127, 14))
        keys = [16, 16] + [64 if y < 14 else 128] * abs(14 - y) + [16] * (x - 129)
    for key in keys:
        old = g.position()
        for _ in range(4):
            g.c.frames(3, key)
            g.c.frames(36, 0)
            if g.position() != old:
                break
    assert g.position() == center, (g.position(), center)


if __name__ == "__main__":
    lib, roms, ed, out, *selected = sys.argv[1:]
    c = ctypes.CDLL(lib)
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    dest = Path(out) / ed
    dest.mkdir(exist_ok=True, parents=True)
    rom = (Path(roms) / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    save = HERE.parent / "24-insignias" / f"{ed.lower()}-24-insignias.sav"
    for g, n, w, h in (
        (37, 8, 24, 20),
        (0, 19, 40, 80),
        (0, 30, 40, 80),
        (0, 38, 140, 20),
    ):
        if selected and str(n) not in selected:
            continue
        file = dest / f"{g}-{n}.png"
        print(file, flush=True)
        with TemporaryDirectory() as tmp, play(c, rom, save, Path(tmp)) as run:
            run.c.frames(32, 0)
            panorama(run, (g, n), w, h, save, camera, 18 if n == 38 else None).save(
                file
            )
