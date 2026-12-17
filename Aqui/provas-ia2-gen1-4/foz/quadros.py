"""Apenas os dois novos mapas. A bateria inicial já está na saída da Rota 114."""

import ctypes
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(HERE.parent / "alerta-234"))
from panorama import panorama, play


def capture(lib, roms, out, ed):
    c = ctypes.CDLL(lib)
    c.read32.restype = ctypes.c_uint32
    c.image.restype = ctypes.c_void_p
    out = Path(out) / ed
    out.mkdir(parents=True, exist_ok=True)
    rom = Path(roms).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        seed = home / "base.sav"
        with ZipFile(HERE.parents[1] / "provas-gen1-4/ia3/rota114/provas.zip") as z:
            seed.write_bytes(z.read(f"{ed}/sem/rio.sav"))
        for n, w, h in [(7, 63, 32), (8, 7, 31)]:
            with play(c, rom, seed, home) as game:
                game.c.frames(32, 0)
                panorama(game, (96, n), w, h, seed).save(out / f"96-{n}.png")
                print(ed, n, flush=True)


if __name__ == "__main__":
    capture(*sys.argv[1:])
