"""Retoma saves públicos na v12 e executa os diagnósticos da v13 em cópias temporárias."""
import argparse
import ctypes
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

from atlas_lunar import HERE, MANIFEST, build
from retomar_ia1 import reopen


def execute(games, bridge, out, ed, checks):
    out.mkdir(parents=True, exist_ok=True)
    if "retomadas" in checks:
        core = ctypes.CDLL(str(bridge))
        core.image.restype = ctypes.c_void_p
        with TemporaryDirectory() as td:
            report = reopen(core, games, ed, Path(td), manifest=MANIFEST)
        (out / f"retomadas-{ed}.json").write_text(json.dumps(report, indent=2) + "\n")
    if "percursos" in checks:
        run([sys.executable, "-B", HERE / "percursos.py", games, bridge, out, ed], check=True)
    probes = [name for name in ("gps", "area_lunar", "fauna") if name in checks]
    if probes:
        with TemporaryDirectory() as td:
            rom = Path(td) / "test.gba"
            rom.write_bytes(build((games / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes(), ed))
            for name in probes:
                extra = [games] if name == "area_lunar" else []
                run([sys.executable, "-B", HERE / f"{name}.py", rom, bridge, out, *extra, ed], check=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("games", "bridge", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    checks = ("retomadas", "percursos", "gps", "area_lunar", "fauna")
    parser.add_argument("--testes", nargs="+", choices=checks, default=checks)
    args = parser.parse_args()
    execute(args.games.resolve(), args.bridge.resolve(), args.out.resolve(), args.edition, args.testes)
