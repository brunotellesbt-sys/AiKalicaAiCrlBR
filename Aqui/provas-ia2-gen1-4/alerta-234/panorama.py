"""Renderiza os terrenos nativos pelo mGBA em duas câmeras por faixa."""

from pathlib import Path
import ctypes, sys, tempfile
from PIL import Image

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "Aqui/provas-gen1-4/ia4/fachadas"))
from vistas import place, play, screen

MAPS = [(37, 0, 26, 30), (0, 30, 40, 80), (37, 56, 24, 100)]


def panorama(g, room, w, h, save, camera=place, last_y=None):
    sheet = Image.new("RGB", (w * 16, h * 16))

    def view(x, y, offsets):
        for dx in offsets:
            u = x + dx
            if not 0 <= u < w:
                continue
            try:
                camera(g, room, (u, y))
                g.c.frames(174, 0)
                if g.unlocked() and g.position() == (u, y):
                    return screen(g.c), u
            except AssertionError:
                pass
            g.c.stop()
            g.boot(save)
        raise ValueError((room, x, y))

    for y in range(0, h, 8):
        for x in range(0, w, 12):
            cx, cy = min(x + 6, w - 1), min(y + 4, h - 1 if last_y is None else last_y)
            a, u = view(cx, cy, [0, -1, 1, -2])
            b, v = view(u, cy, [-3, 3, -4, 4, -5, 5])
            # Obter da segunda câmera o retângulo encoberto pelo jogador.
            b0 = 112 + 16 * (u - v)
            a.paste(b.crop((b0 - 8, 48, b0 + 24, 104)), (104, 48))
            left, top = 112 + 16 * (x - u), 72 + 16 * (y - cy)
            sheet.paste(a.crop((left, top, left + 192, top + 128)), (x * 16, y * 16))
    return sheet


if __name__ == "__main__":
    (
        bridge,
        roms,
        ed,
        out,
    ) = sys.argv[1:]
    core = ctypes.CDLL(bridge)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    rom = Path(roms) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    save = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    for a, b, w, h in MAPS:
        print(a, b, flush=True)
        with (
            tempfile.TemporaryDirectory() as tmp,
            play(core, rom.resolve(), save, Path(tmp)) as run,
        ):
            run.c.frames(32, 0)
            panorama(run, (a, b), w, h, save).save(out / f"{a}-{b}.png")
