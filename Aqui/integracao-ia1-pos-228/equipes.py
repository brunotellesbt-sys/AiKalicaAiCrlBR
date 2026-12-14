"""Compara o mGBA no par integrado com as equipes geradas no ensaio do #230."""
import argparse
import ctypes
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
MANUAL = HERE.parent / "ia5-camaras-e-treino/golpes/manuais"
sys.path.insert(0, str(MANUAL))
from ensaiar import limits, seed_path, campaign, cup
from batalha import Run, FIELD, Services


def run(games, lib, out, ed, lunar):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    rom = games.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    raw = rom.read_bytes()
    digest = sha256(raw).hexdigest()
    manifest = HERE.parents[1] / "mods/hoenn/gen1-4-golpes-manuais/manifest.json"
    assert digest == json.loads(manifest.read_bytes())[ed]["rom_sha256"]
    label = "equipes"
    if lunar:
        # The IA 4 and IA 5 test harnesses each import their own batalha.py.
        raw = subprocess.check_output(
            [sys.executable, "-B", HERE / "atlas_lunar.py", rom, ed]
        )
        assert len(raw) == 33554432
        digest = sha256(raw).hexdigest()
        label = "equipes-lua"
    seed = seed_path(ed)
    report = dict(rom=digest, save=sha256(seed.read_bytes()).hexdigest(), suites={})
    for suite in ("limites", "pwt", "banco"):
        reference = json.loads(gzip.decompress((MANUAL / f"{suite}-{ed}.json.gz").read_bytes()))
        assert report["save"] == reference["save"]
        with TemporaryDirectory() as folder:
            if lunar:
                rom = Path(folder) / "test.gba"
                rom.write_bytes(raw)
            game = Run(core, rom, seed, Path(folder), FIELD)
            try:
                svc = Services(game)
                assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2
                if suite == "limites":
                    result = limits(svc)
                elif suite == "pwt":
                    result = cup(svc)
                else:
                    result = campaign(svc, raw)
            finally:
                core.stop()
        data = json.dumps(result, separators=(",", ":")).encode()
        assert json.loads(data) == reference["depois"], suite
        report["suites"][suite] = sha256(data).hexdigest()
        print(ed, suite, report["suites"][suite], flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{label}-{ed}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("games", "lib", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("ed", choices=("Normal", "Hard"))
    p.add_argument("--lunar", action="store_true")
    run(**vars(p.parse_args()))
