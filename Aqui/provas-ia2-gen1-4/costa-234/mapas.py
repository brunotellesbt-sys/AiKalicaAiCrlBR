"""Mosaicos do terreno nas duas versões. Usar na raiz."""

import ctypes
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "alerta-234"))
from panorama import place, play, panorama


def camera(g, room, center):
    x, y = center
    # O script de warp interpreta a coordenada como byte com sinal.
    start = min(x, 127)
    place(g, room, (start, y))
    if x > start:
        g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
        for _ in range(x - start + 1):
            if g.position() == (x, y):
                break
            g.c.frames(3, 16)
            g.c.frames(35, 0)
        assert g.position() == (x, y), (g.position(), center)


def maps(core, rom, ed, out):
    out.mkdir(exist_ok=True, parents=True)
    save = HERE.parent / "24-insignias" / f"{ed.lower()}-24-insignias.sav"
    for n, w, h in [(8, 24, 20), (30, 24, 120), (61, 144, 20)]:
        dest = out / f"37-{n}.png"
        print(dest, flush=True)
        with TemporaryDirectory() as tmp, play(core, rom, save, Path(tmp)) as run:
            run.c.frames(32, 0)
            panorama(run, (37, n), w, h, save, camera, 16 if n == 61 else None).save(
                dest
            )


if __name__ == "__main__":
    bridge, folder, ed, out = sys.argv[1:]
    core = ctypes.CDLL(bridge)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    maps(
        core,
        (Path(folder) / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve(),
        ed,
        Path(out) / ed,
    )
