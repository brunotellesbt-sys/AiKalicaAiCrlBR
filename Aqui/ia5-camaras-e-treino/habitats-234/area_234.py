"""Open the AREA pages and cycle the native zoom for the species in the alert."""

import argparse
import ctypes
from pathlib import Path
import json
import os
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "area"))
from verificar import AREA, census, digest, locations, visit

from trechos import COAST, TARGETS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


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
    profile = p.add_mutually_exclusive_group()
    profile.add_argument("--lua", type=Path)
    profile.add_argument(
        "--costa", action="store_true", help="Pallet, Rota 115 e Water Path após o #248"
    )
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
        if args.lua or args.costa:
            from provas import Run, FIELD, Services

            run = Run(c, rom, save, Path(td), FIELD)
            try:
                svc = Services(run)
                counts = [svc.native(0x0817A0F8, n) for n in range(1, 494)]
                assert counts == list(map(len, rows.values())) and sum(counts) == 977
                assert [i for i, n in enumerate(counts, 1) if not n] == [489]
                assert counts[455:457] == [131, 131]
                log["contagens"] = counts
            finally:
                c.stop()
        else:
            log["contagens"] = census(c, rom, save, Path(td), rows)
        targets = COAST if args.costa else TARGETS
        for n, points in rows.items():
            selected = (
                n in (456, 457, 488, 491, 492)
                if args.lua
                else any(mid in targets for mid, x, y in points)
            )
            if selected:
                log["menu"][n] = visit(
                    c,
                    rom,
                    save,
                    Path(td),
                    n,
                    points,
                    "campanha",
                    pics,
                    focus_maps=COAST if args.costa else (),
                )
                print(ed, n, len(points), flush=True)
    (dest / "area.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
