"""Repetir no par atual as chegadas da costa do #253 e o braço norte do #255."""

from pathlib import Path
import ctypes, sys
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-recuo"
if __name__ == "__main__":
    lib, old, roms, out, case, ed = sys.argv[1:]
    target = Path(roms).resolve()
    if case == "costa":
        c = ctypes.CDLL(lib)
        c.image.restype = ctypes.c_void_p
        c.read32.restype = ctypes.c_uint32
        coast = run_path(str(HERE.parent / "costa-234/costa.py"))
        coast["run"](
            c,
            ed,
            Path(old),
            target,
            Path(out) / ed,
            [],
            retreat=run_path(str(PACK / "montar.py")),
        )
    elif case == "lavender":
        north = run_path(str(ROOT / "Aqui/provas-gen1-4/ia4/lavender-norte/porto.py"))
        north["record"](
            Path(lib), Path(old).resolve(), target, Path(out), ed, target=PACK
        )
    else:
        raise ValueError(case)
