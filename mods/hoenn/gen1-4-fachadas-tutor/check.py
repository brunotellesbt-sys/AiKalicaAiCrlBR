"""Check #212, #213 and #214 independently and compare the native tests on their joint release."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ISLANDS = HERE.parent / "gen1-4-fachadas"
TUTOR = HERE.parent / "gen1-4-reaprendizado"
COAST = ROOT / "Aqui/provas-gen1-4/ia4/fachadas"
MENUS = ROOT / "Aqui/ia5-camaras-e-treino/golpes/menus"


def read(path):
    return json.loads(path.read_bytes())


def check_islands(ed, rows):
    reference = read(COAST / f"{ed}.json")
    assert reference["rom_sha256"] == read(ISLANDS / "manifest.json")[ed]["rom_sha256"]
    target = read(HERE / "manifest.json")[ed]["rom_sha256"]
    assert len(rows) == 18
    for index, (row, old) in enumerate(zip(rows, reference["cases"], strict=True)):
        assert row["route"]["island"] == index
        assert row["route"] == dict(old["route"], rom_sha256=target)
        for label in ("save", "surf_save"):
            # The clock can change new batteries. Compare every location and grid count.
            current = dict(row[label])
            for key in ("old_sha256", "after_sha256"):
                if key in old[label]:
                    assert len(bytes.fromhex(current[key])) == 32
                    current[key] = old[label][key]
            assert current == old[label], (ed, index, label)
        assert row["save"]["old_sha256"] != row["save"]["after_sha256"]
    assert sum(r["route"]["steps"] for r in rows) == 682
    assert sum(r["save"]["checked_tiles_per_boot"] for r in rows) == 24916
    assert sum(r["surf_save"]["checked_tiles"] for r in rows) == 24916


def check_evidence(ed):
    if not __debug__:
        raise RuntimeError("Run without -O")
    native = HERE / "native"
    check_islands(ed, read(native / "ilhas.json")[ed])
    verify = run_path(str(MENUS / "verificar.py"))["verify"]
    with ZipFile(native / "saves.zip") as z:
        assert len(z.namelist()) == 16
        verify(ed, z, combined=True)


def install(parent, ed, apply):
    if not __debug__:
        raise RuntimeError("Run without -O")

    def load(pack):
        meta = read(pack / "manifest.json")[ed]
        delta = (pack / f"{ed}.bps").read_bytes()
        assert sha256(parent).hexdigest() == meta["parent_sha256"]
        assert sha256(delta).hexdigest() == meta["bps_sha256"]
        result = apply(delta, parent)
        assert len(result) == len(parent) and sha256(result).hexdigest() == meta["rom_sha256"]
        return result

    fix = run_path(str(TUTOR / "build.py"))["fix"]
    assert fix(parent) == load(TUTOR)
    release = load(HERE)
    welcome = HERE.parent / "gen1-4-pallet-welcome"
    dialogue = run_path(str(welcome / "build.py"))["fix"]
    assert dialogue(fix(load(ISLANDS))) == release
    assert sha256(release).hexdigest() == read(welcome / "joint.json")[ed]["target"]
    assert parent[0x90495C:0x9098B4] == release[0x90495C:0x9098B4]
    check_evidence(ed)
    return release


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--islands", type=Path, help="Aggregate a fresh set of native reports")
    args = parser.parse_args()
    if args.islands:
        cases = {}
        for ed in ("Normal", "Hard"):
            cases[ed] = [{
                name: read(args.islands / ed / f"{i:02}-{suffix}.json")
                for name, suffix in (("route", "trajeto"), ("save", "save"), ("surf_save", "mar"))
            } for i in range(18)]
            check_islands(ed, cases[ed])
        (args.islands / "ilhas.json").write_text(json.dumps(cases, indent=2) + "\n")
    else:
        for ed in ("Normal", "Hard"):
            check_evidence(ed)
