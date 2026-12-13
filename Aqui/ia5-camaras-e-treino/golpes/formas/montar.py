"""Combine the independent #212 and #213 changes in temporary Gen 1–4 test images."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PACKS = ROOT / "mods/hoenn"
BASE = PACKS / "gen1-4-varas-sevii"
LAYERS = ("gen1-4-reaprendizado", "gen1-4-fachadas")
EDITIONS = ("Normal", "Hard")
sys.path[:0] = [str(ROOT / "tools/unova"), str(ROOT / "tools/hoenn")]
from bps import apply
from verify_gen1_4_atlas_campaign import changed_bytes


def digest(data):
    return sha256(data).hexdigest()


def manifest(directory, ed):
    return json.loads((directory / "manifest.json").read_bytes())[ed]


def combine(source, ed):
    origin = digest(source)
    assert origin == manifest(BASE, ed)["rom_sha256"]
    combined, changes, layers = bytearray(source), {}, {}
    for name in LAYERS:
        package = PACKS / name
        ref = manifest(package, ed)
        patch = (package / f"{ed}.bps").read_bytes()
        assert ref["parent_sha256"] == origin and digest(patch) == ref["bps_sha256"]
        target = apply(patch, source)
        assert len(target) == len(source) and digest(target) == ref["rom_sha256"]
        edits = changed_bytes(source, target)
        assert edits and changes.keys().isdisjoint(edits)
        changes.update(edits)
        layers[name] = dict(bytes=len(edits), rom=digest(target), bps=digest(patch))
    for offset, value in changes.items():
        combined[offset] = value
    assert changed_bytes(source, combined) == changes
    return bytes(combined), dict(base=origin, camadas=layers, rom=digest(combined))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base210", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    assert args.out.resolve() not in (args.base210.resolve(), HERE)
    args.out.mkdir(exist_ok=True, parents=True)
    results = {}
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        image, results[ed] = combine((args.base210 / name).read_bytes(), ed)
        (args.out / f"{ed}.gba").write_bytes(image)
    (args.out / "bases.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
