"""Mapa completo das três áreas emoldurando as duas passagens."""

from pathlib import Path
from tempfile import TemporaryDirectory
import ctypes
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "alerta-234"))
from panorama import panorama, play

if __name__ == "__main__":
    lib, roms, ed, out, height = sys.argv[1:]
    c = ctypes.CDLL(lib)
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    dest = Path(out) / ed
    dest.mkdir(parents=True, exist_ok=True)
    rom = (Path(roms) / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    save = HERE.parent / "24-insignias" / f"{ed.lower()}-24-insignias.sav"
    for m, w, h in ((13, 20, int(height)), (28, 100, 20), (29, 40, 80)):
        with TemporaryDirectory() as tmp, play(c, rom, save, Path(tmp)) as run:
            run.c.frames(32, 0)
            panorama(run, (0, m), w, h, save).save(dest / f"0-{m}.png")
