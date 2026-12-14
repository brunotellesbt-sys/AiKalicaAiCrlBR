"""Percursos pelo controle nas cópias com os índices nativos de 96.6."""
import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from atlas_lunar import OLD, build
from migracao import trial
from viagem import trip

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("games", "bridge", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ed = args.edition
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with TemporaryDirectory() as td, ZipFile(OLD / "provas" / f"{ed}.zip") as z:
        report = trial(core, args.games.resolve(), ed, Path(td), z, build=build)
    (args.out / f"surf-{ed}.json").write_text(json.dumps(report, indent=2) + "\n")
    trip(args, build=build)
