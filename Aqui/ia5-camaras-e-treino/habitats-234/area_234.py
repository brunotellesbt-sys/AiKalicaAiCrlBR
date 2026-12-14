"""Open the AREA pages and cycle the native zoom for the species in the alert."""

import argparse
import ctypes
from pathlib import Path
import json
import os
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "area"))
from verificar import AREA, census, digest, locations, visit

from trechos import TARGETS


def game(ed):
    return (
        Path(os.environ.get("IA5_ROMS", ROOT / "roms")) / f"Pokemon-Journey-Gen1-4-{ed}.gba",
        ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav",
    )


def bridge(lib):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    return c


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("ed", choices=["Normal", "Hard"])
    p.add_argument("out", type=Path)
    p.add_argument("--lua", type=Path)
    args = p.parse_args()
    ed = args.ed
    rom, save = game(ed)
    if args.lua:
        rom = args.lua / rom.name
    rows = locations(rom.read_bytes()[AREA])
    c = bridge(args.lib)
    dest = args.out / ed
    if args.lua:
        dest = dest / "proposta"
    pics = dest / "dex"
    pics.mkdir(parents=True, exist_ok=True)
    log = dict(rom=digest(rom.read_bytes()), save=digest(save.read_bytes()), menu={})
    with tempfile.TemporaryDirectory() as td:
        if args.lua:
            from provas import Run, FIELD, Services

            run = Run(c, rom, save, Path(td), FIELD)
            try:
                svc = Services(run)
                counts = [svc.native(0x0817A0F8, n) for n in range(1, 494)]
                assert counts == list(map(len, rows.values())) and sum(counts) == 977
                log["contagens"] = counts
            finally:
                c.stop()
        else:
            log["contagens"] = census(c, rom, save, Path(td), rows)
        for n, points in rows.items():
            selected = (
                n in (456, 457, 488, 491, 492) if args.lua else any(mid in TARGETS for mid, x, y in points)
            )
            if selected:
                log["menu"][n] = visit(c, rom, save, Path(td), n, points, "campanha", pics)
                print(ed, n, len(points), flush=True)
    (dest / "area.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
