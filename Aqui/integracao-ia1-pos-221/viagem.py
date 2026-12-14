"""Repete a viagem do #207 com o índice 96.6, as portas transferidas e a campanha com Harden."""

import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from migracao import BEACH, candidate
from partidas_ia1 import ROOT, digest, play
import cameras
import teste


def trip(args, *, build=candidate):
    ed = args.edition
    args.rom = args.games / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    parent = args.rom.read_bytes()
    data = build(parent, ed)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    high = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias" / f"{ed.lower()}-24-insignias.sav"
    with TemporaryDirectory() as td:
        tmp = Path(td)
        teste.exercise(args, tmp, parent, data, beach=BEACH)
        proof = json.loads((tmp / "resultado.json").read_bytes())
        assert proof["private_sha256"] == digest(data)
        rom = tmp / "check.gba"
        rom.write_bytes(data)
        with play(core, rom, high, tmp) as run:
            proof["cameras"] = cameras.inspect(run, data, tmp, beach=BEACH)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"viagem-{ed}.json").write_text(json.dumps(proof, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("games", "bridge", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    trip(parser.parse_args())
