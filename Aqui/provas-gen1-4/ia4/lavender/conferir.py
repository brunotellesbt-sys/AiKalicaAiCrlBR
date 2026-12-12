"""Check #195 and #196 together using the published #191 ROMs as inputs."""

import argparse
import ctypes
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / "ginasios"),
    str(Path(__file__).resolve().parents[4] / "tools/hoenn"),
]
from build_gen1_4_good_rod import apply
from flannery import journey
from percorrer import capture, change_map
from praia import check
from revisao import MANIFEST, ROOT, Run, unlock


def sha(b):
    return hashlib.sha256(b).hexdigest()


def compose(ed, source):
    mods = ROOT / "mods/hoenn"
    meta = MANIFEST[ed]
    directory = mods / "gen1-4-lavender-workshop"
    workshop = json.loads((directory / "validation.json").read_text())[ed]["recovery"]
    assert sha(source) == meta["birth"]
    public = apply(
        (mods / "gen1-4-eon-ticket" / f"{ed}-apos-191.bps").read_bytes(), source
    )
    assert sha(public) == workshop["parent"] == meta["parent"]
    tower = apply((directory / workshop["patch"]).read_bytes(), public)
    assert sha(tower) == workshop["target"]
    gym = apply((mods / "gen1-4-lavaridge" / f"{ed}-apos-192.bps").read_bytes(), public)
    assert sha(gym) == meta["target"]
    assert len(tower) == len(gym) == len(public)
    merged = bytearray(public)
    n1 = n2 = 0
    for i, (old, first, second) in enumerate(zip(public, tower, gym)):
        if old != first:
            assert old == second
            merged[i] = first
            n1 += 1
        if old != second:
            merged[i] = second
            n2 += 1
    assert (n1, n2) == (84, 91)
    return merged, {
        "public": sha(public),
        "workshop": sha(tower),
        "lavaridge": sha(gym),
        "combined": sha(merged),
        "bytes": [n1, n2],
    }


def tower(run, steps, tmp, out):
    assert (run.location(), run.position()) == ((35, 88), (21, 9))
    run.c.frames(240, 0)
    capture(run.c).save(out / "patamar.png")
    run.walk("down", 1)
    assert run.position() == (21, 10)
    capture(run.c).save(out / "passo.png")
    # Use the historical exit controls, starting immediately after the first step.
    for frame, length, key in steps:
        if frame < 2646:
            continue
        run.c.frames(
            length, {0: 0, 1: 2, 8: 8, 16: 64, 32: 128, 64: 32, 128: 16, 256: 1}[key]
        )
        if run.location() != (35, 88):
            break
    run.c.frames(300, 0)
    assert run.location() == (37, 4) and run.position() == (18, 7) and run.unlocked(), (
        run.location(),
        run.position(),
    )
    town = run.location()
    run.save_continue(tmp / "cidade.sav")
    assert (run.location(), run.position()) == (town, (18, 7))
    capture(run.c).save(out / "cidade.png")
    change_map(run, 64, (35, 88))
    assert run.position() == (11, 18)
    return {
        "landing": [21, 9],
        "step": [21, 10],
        "town": town,
        "continue_at": [18, 7],
        "reentry": run.position(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("edition", choices=tuple(MANIFEST))
    for name in ("birth", "bridge", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    ed = args.edition
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    out = args.output / ed
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rom = tmp / "test.gba"
        full, result = compose(
            ed, (args.birth / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
        )
        rom.write_bytes(full)
        result["edition"] = ed
        result["proposal"] = check(full)
        legacy = tmp / "tower.sav"
        with ZipFile(ROOT / f"Aqui/ia6-kanto/interiores/{ed}.zip") as z:
            legacy.write_bytes(z.read("torre/recovery/antes/jogo.sav"))
            steps = json.loads(z.read("torre/recovery/antigo/resultado.json"))[
                "controls"
            ]
        run = Run(core, rom, legacy, tmp, 0x081A7A31)
        try:
            result["tower"] = tower(run, steps, tmp, out)
        finally:
            core.stop()

        save = (
            ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
        )
        seed, result["rival"] = unlock(
            SimpleNamespace(edition=ed, rom=rom, save=save, output=tmp), core
        )
        run = Run(core, rom, seed, tmp, 0x081A7A31)
        try:
            result["gym"] = journey(run, out, tmp)
        finally:
            core.stop()
        (out / "resultado.json").write_text(json.dumps(result, indent=2) + "\n")
        print(ed, "OK", flush=True)


if __name__ == "__main__":
    main()
