"""Test the actual campaign bytes with #224 door, camera, capture and Continue controls."""
import argparse
import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'Aqui/provas-gen1-4/ia4/lavender/transferencia'))
from transferir import BEACH
from cameras import inspect
from partidas import areas, old_doors, reopen
from teste import exercise, maps, panorama, play

LUA = ROOT / "Aqui/provas-gen1-4/ia3/lua"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ["rom", "candidate", "bridge", "output"]:
        p.add_argument(name, type=Path)
    args = p.parse_args()
    ed = args.edition
    out = args.output / ed
    out.mkdir(exist_ok=True, parents=True)
    high = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (ed.lower() + "-24-insignias.sav")
    )
    with (
        TemporaryDirectory() as td,
        ZipFile(LUA / "provas.zip") as proof,
        ZipFile(LUA / "compatibilidade.zip") as pairs,
    ):
        tmp = Path(td)
        parent, data = args.rom.read_bytes(), args.candidate.read_bytes()
        report = dict(parent=sha256(parent).hexdigest(), rom=sha256(data).hexdigest())
        manifest = json.loads((ROOT / "mods/hoenn/gen1-4-lavender-lunar/manifest.json").read_bytes())[ed]
        assert report["parent"] == manifest["parent_sha256"] and report["rom"] == manifest["rom_sha256"]
        before = tmp / "before.gba"
        before.write_bytes(parent)
        config = SimpleNamespace(rom=before, edition=ed, bridge=args.bridge)
        exercise(config, out, parent, data, beach=BEACH)
        core = ctypes.CDLL(str(args.bridge.resolve()))
        core.image.restype = ctypes.c_void_p
        rom = tmp / (ed + ".gba")
        rom.write_bytes(data)
        records, cart, _ = maps(data, parent, beach=BEACH)
        report["doors"] = old_doors(
            core, args.rom.resolve(), rom, cart, records[492], high, tmp, out
        )
        report["saves"] = reopen(core, rom, cart, ed, tmp, out, proof, pairs, target_version=13)
        report["area_views"] = areas(core, rom, ed, tmp, out)
        with play(core, rom, high, tmp) as run:
            report["cameras"] = inspect(run, data, out, beach=BEACH)
        with play(core, rom, high, tmp) as run:
            panorama(run, out, full=True, beach=BEACH)
        (out / "portas.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
