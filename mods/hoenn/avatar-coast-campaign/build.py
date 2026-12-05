"""Combine Gen 1–4 coastal and campaign repairs on the persistent-avatar ROM."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "tools/hoenn")]

from prepare_gen1_4_postgame_repairs import LAYOUTS, build as repair_campaign
from unova.bps import apply

coast = import_module("mods.hoenn.coastal-frontier.build")
# The ten map layouts and the Atlas data move together in the avatar build.
AVATAR_SHIFT = 0x110


def rebuild(parent, edition):
    delta = coast.DATA_DELTA + AVATAR_SHIFT
    coast.check_layouts(parent, LAYOUTS["avatar-coast"].map_groups, delta)
    camera = coast.layer("coastal-camera").rebuild(parent, data_delta=delta)
    lighting = coast.layer("harbor-light").rebuild(camera)
    # The campaign builder authenticates the entire intermediate ROM.
    return repair_campaign(lighting, edition, "avatar-coast")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path, help="ROM persistent-avatar do PR #150")
    parser.add_argument("output", type=Path, help="novo arquivo GBA")
    parser.add_argument("--rebuild", action="store_true", help="recompilar os reparos com GNU Arm")
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    parent_sha = coast.digest(parent)
    records = json.loads((HERE / "validation.json").read_bytes())["editions"]
    edition = next((e for e, row in records.items() if row["parent_sha256"] == parent_sha), None)
    if edition is None:
        parser.error("A base deve ser a Gen 1–4 Normal ou Hard do PR #150")
    record = records[edition]
    if args.rebuild:
        result = rebuild(parent, edition)
    else:
        patch = (HERE / f"{edition}.bps").read_bytes()
        if coast.digest(patch) != record["patch_sha256"]:
            parser.error("SHA-256 do BPS divergente")
        result = apply(patch, parent)
    if coast.digest(result) != record["rom_sha256"]:
        parser.error("SHA-256 da candidata divergente")
    coast.verify_atlas(result, AVATAR_SHIFT)
    with args.output.open("xb") as target:
        target.write(result)
    print(edition, record["rom_sha256"], args.output)


if __name__ == "__main__":
    main()
