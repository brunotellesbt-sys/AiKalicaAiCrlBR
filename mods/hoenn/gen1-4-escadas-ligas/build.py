"""Combina os vestíbulos do #216 e a retomada de região do #219 no #215."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAIRS = ROOT / "Aqui/integracao-ia1-pos-210"
REGION = HERE.parent / "gen1-4-regiao-continue"
sys.path.insert(0, str(REGION))
from regiao import apply, bps, fix, sha


def build(ed, source, stairs, output):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    original = (source / name).read_bytes()
    halls = (stairs / f"{ed}.gba").read_bytes()
    tested = json.loads((STAIRS / "provas/escadas.json").read_bytes())[ed]["patch"]
    meta = json.loads((REGION / "manifest.json").read_bytes())[ed]
    assert sha(original) == meta["parent_sha256"] == tested["parent_sha256"]
    assert sha(halls) == tested["rom_sha256"]
    patch = (REGION / f"{ed}.bps").read_bytes()
    assert sha(patch) == meta["bps_sha256"]
    league = apply(patch, original)
    assert league == fix(original) and sha(league) == meta["rom_sha256"]
    from vestibulos import transform
    from verify_gen1_4_atlas_campaign import changed_bytes

    first = changed_bytes(original, halls)
    second = changed_bytes(original, league)
    assert len(first) == tested["bytes_changed"] and not first.keys() & second.keys()
    target = fix(halls)
    assert transform(league) == target and changed_bytes(original, target) == first | second
    assert target[0x90495C:0x9098B4] == original[0x90495C:0x9098B4]
    delta = bps(original, target)
    assert apply(delta, original) == target
    (output / f"{ed}.gba").write_bytes(target)
    (output / f"{ed}.bps").write_bytes(delta)
    return dict(parent_sha256=sha(original), bps_sha256=sha(delta), rom_sha256=sha(target),
                halls_sha256=sha(halls), league_sha256=sha(league),
                changed_bytes={"halls": len(first), "continue": len(second)})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base210", "base215", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if args.out.resolve() in {args.base210.resolve(), args.base215.resolve(), HERE}:
        parser.error("Use outra pasta para o resultado")
    args.out.mkdir(exist_ok=True, parents=True)
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        run_path(str(STAIRS / "escadas.py"))["prepare"](ROOT, args.base210, args.base215, Path(tmp))
        results = {ed: build(ed, args.base215, Path(tmp), args.out) for ed in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(results, indent=2) + "\n")
