"""Compose #212, #213 and #214 on the published #210 cartridges, without the Lavender pilot."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PACKS = HERE.parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha
from verify_gen1_4_atlas_campaign import changed_bytes


def build(edition, games, output):
    name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    source = (games / name).read_bytes()
    assert sha(source) == json.loads((PACKS / "gen1-4-varas-sevii/manifest.json").read_bytes())[edition]["rom_sha256"]
    tutor = PACKS / "gen1-4-reaprendizado"
    islands = PACKS / "gen1-4-fachadas"
    teach = run_path(str(tutor / "build.py"))["fix"]
    coast = run_path(str(islands / "fachadas.py"))["transform"]

    def standalone(pack):
        row = json.loads((pack / "manifest.json").read_bytes())[edition]
        patch = (pack / f"{edition}.bps").read_bytes()
        assert sha(patch) == row["bps_sha256"] and sha(source) == row["parent_sha256"]
        target = apply(patch, source)
        assert len(source) == len(target) and sha(target) == row["rom_sha256"]
        return target

    taught, adjusted = standalone(tutor), standalone(islands)
    assert taught == teach(source) and adjusted == coast(source)[0]
    event, terrain = changed_bytes(source, taught), changed_bytes(source, adjusted)
    assert len(event) == 17 and not event.keys() & terrain.keys()
    welcome = PACKS / "gen1-4-pallet-welcome"
    dialogue = run_path(str(welcome / "build.py"))["fix"]
    text = dialogue(source)
    proof = json.loads((welcome / "validation.json").read_bytes())[edition]
    delta = (welcome / f"{edition}.bps").read_bytes()
    assert sha(source) == proof["parent"] and sha(delta) == proof["bps"]
    assert sha(text) == proof["target"] and text == apply(delta, source)
    lines = changed_bytes(source, text)
    assert not lines.keys() & (event.keys() | terrain.keys())
    result = dialogue(teach(adjusted))
    assert result == coast(teach(text))[0]
    assert changed_bytes(source, result) == event | terrain | lines
    reference = json.loads((welcome / "joint.json").read_bytes())[edition]
    assert sha(result) == reference["target"]
    assert reference["changes"] == {
        "reaprendizado": len(event), "fachadas": len(terrain), "pallet-welcome": len(lines)
    }
    assert result[0x90495C:0x9098B4] == source[0x90495C:0x9098B4]
    patch = bps(source, result)
    assert apply(patch, source) == result
    (output / name).write_bytes(result)
    (output / f"{edition}.bps").write_bytes(patch)
    return dict(parent_sha256=sha(source), bps_sha256=sha(patch), rom_sha256=sha(result))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    assert args.out.resolve() not in (args.games.resolve(), HERE)
    args.out.mkdir(parents=True, exist_ok=True)
    report = {e: build(e, args.games, args.out) for e in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
