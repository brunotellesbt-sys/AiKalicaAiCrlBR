from pathlib import Path
import sys

sys.path[:0] = [
    str(Path.cwd() / "Aqui/provas-ia2-gen1-4/alerta-234"),
    str(Path.cwd() / "Aqui/provas-gen1-4/ia3/rota114"),
]
from costa import Coast
from panorama import play, panorama
import ctypes, tempfile

lib, base, out, ed = sys.argv[1:5]
out = Path(out)
out.mkdir(parents=True, exist_ok=True)
c = ctypes.CDLL(lib)
c.read32.restype = ctypes.c_uint32
c.image.restype = ctypes.c_void_p
rom = Path(base).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
seed = Path(f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav").resolve()
coast = Coast(rom.read_bytes())
keys = [
    (93, 9),
    (94, 2),
    (93, 93),
    (94, 28),
    (94, 55),
    (93, 79),
    (94, 30),
    (95, 98),
    (94, 16),
    (95, 85),
    (93, 60),
    (95, 91),
    (94, 73),
    (94, 79),
]
with tempfile.TemporaryDirectory() as tmp:
    for g, n in keys:
        f = out / f"{g}-{n}.png"
        if f.exists():
            continue
        w, h = coast.layout(g, n)[:2]
        with play(c, rom, seed, Path(tmp)) as game:
            game.c.frames(32, 0)
            frame = panorama(game, (g, n), w, h, seed)
            frame.save(f)
        print(f.name, flush=True)
