"""Inspecione exclusivamente as 192 casas novas de Surf. O primeiro SAVE já está em x=7."""

import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ensaio import HERE, PILOT, assemble, digest, experiment

# ensaio inclui os módulos da campanha e do Atlas no caminho de importação.
# isort: split
from costa import Coast
from travessias import FIELD, Campaign, Voyage, bridge


def run(core, rom, ed, lane, folder, archive):
    first = ("corrigido" if lane == 17 else f"linha{lane}") + f"/{ed}/mar/"
    save = archive.read(first + "save-1.sav")
    original = json.loads(archive.read(first + "sonda.json"))
    assert original["files"]["save-1.sav"] == digest(save)
    assert PILOT[ed] == digest(rom.read_bytes()) == original["rom"]
    target = folder / ed / str(lane)
    target.mkdir(parents=True)
    with TemporaryDirectory() as work:
        src = Path(work) / "inicio.sav"
        src.write_bytes(save)
        try:
            game = Voyage(core, rom, src, Path(work), FIELD)
            game.table, game.coast = Campaign(rom).symbols(), Coast(rom.read_bytes())
            game.out, game.track, game.buttons, game.steps = target, [], [], []
            game.files, game.saves, game.atlas = {}, {}, {}
            game.version = game.var(0x40DC)
            assert game.version == 13
            for x in range(7, 71):
                if x > 7:
                    game.travel("R")
                game.observe((95, 67, x, lane))
                game.snap(f"{x:02d}-campo")
                game.chart(f"{x:02d}")
                if x % 16 == 0:
                    print(ed, lane, x, flush=True)
            assert len(game.steps) == 63 and len(game.atlas) == 128
            assert all(
                (g, n, y) == (95, 67, lane) and 7 <= x <= 70
                for g, n, x, y, *_ in game.track
            )
            report = {
                "rom": PILOT[ed],
                "seed": digest(save),
                "files": game.files,
                "steps": game.steps,
                "track": game.track,
                "buttons": game.buttons,
                "atlas": game.atlas,
            }
            (target / "faixa.json").write_text(json.dumps(report, indent=1) + "\n")
            print(ed, lane, "OK", flush=True)
        finally:
            core.stop()


def main():
    if not __debug__:
        raise RuntimeError("Usar Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("roms", type=Path)
    p.add_argument("lib", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("ed", choices=PILOT)
    p.add_argument(
        "--faixas", nargs="+", type=int, choices=(17, 18, 19), default=[17, 18, 19]
    )
    args = p.parse_args()
    core = bridge(args.lib.resolve())
    core.read32.restype = ctypes.c_uint32
    with TemporaryDirectory() as tmp, ZipFile(HERE / "provas.zip") as archive:
        temp = Path(tmp)
        name = f"Pokemon-Journey-Gen1-4-{args.ed}.gba"
        rom = temp / name
        rom.write_bytes(
            experiment((args.roms / name).read_bytes(), args.ed, assemble(temp))
        )
        for lane in args.faixas:
            run(core, rom, args.ed, lane, args.out, archive)


if __name__ == "__main__":
    main()
