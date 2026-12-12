"""Apply the Two Island relearner fix to the two #210 builds, keeping the party picker."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

# Offsets in both Gen 1–4 editions. Fallarbor already calls the right special.
CHECK = 0x36F125
RESULT = 0x36F142
OLD = bytes.fromhex("21 05 80 00 00 06 01 c4 f1 36 08 05 36 f1 36 08 02")
HAS_MOVE = bytes.fromhex("25 4b 01 21 0d 80 00 00 06 01")
TEACH = bytes.fromhex("25 e3 00 27")


def fix(source):
    # Validate the two reference sequences, the egg guard and the original branch targets.
    assert source[0x2BB15D:0x2BB167] == HAS_MOVE
    assert source[0x2BB179:0x2BB184] == TEACH + bytes.fromhex("21 0d 80 00 00 06 01")
    assert source[CHECK - 14 : CHECK] == bytes.fromhex("25 4a 01 21 0d 80 01 00 06 01 d2 f1 36 08")
    assert source[CHECK : CHECK + len(OLD)] == OLD
    assert source[RESULT - 4 : RESULT + 11] == TEACH + bytes.fromhex("21 04 80 00 00 06 01 00 f1 36 08")

    # special Special_HasMoveToRelearn, compare VAR_RESULT with zero.
    # Keep the branch to 'no moves'. Fall through to 0x36F136 using three nops
    # in the space previously occupied by goto 0x36F136 and end.
    new = HAS_MOVE + OLD[7:11] + bytes(3)
    assert len(new) == len(OLD)
    out = bytearray(source)
    out[CHECK : CHECK + len(OLD)] = new
    # TeachMoveRelearnerMove returns success via VAR_RESULT, even for party slot zero.
    out[RESULT + 1] = 0x0D
    return bytes(out)


def build(edition, games, output):
    name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    source = (games / name).read_bytes()
    parent = json.loads((HERE.parent / "gen1-4-varas-sevii/manifest.json").read_bytes())[edition]
    assert sha(source) == parent["rom_sha256"], (edition, sha(source))
    target = fix(source)
    patch = bps(source, target)
    assert apply(patch, source) == target
    (output / name).write_bytes(target)
    (output / f"{edition}.bps").write_bytes(patch)
    return dict(parent_sha256=sha(source), bps_sha256=sha(patch), rom_sha256=sha(target))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("games", type=Path, help="directory of #210 cartridges")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    assert args.out.resolve() not in (args.games.resolve(), HERE)
    args.out.mkdir(parents=True, exist_ok=True)
    report = {e: build(e, args.games, args.out) for e in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
