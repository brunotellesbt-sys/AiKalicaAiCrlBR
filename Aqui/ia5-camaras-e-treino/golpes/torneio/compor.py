"""Reproduce the unpublished #216 + #219 control on a copy of #215."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "formas"))
from nativo import ROOT, EDITIONS, digest, expected_rom

sys.path[:0] = [str(ROOT / "tools/unova"), str(ROOT / "tools/hoenn")]
from bps import apply
from verify_gen1_4_atlas_campaign import changed_bytes


def patched(source, ed, name):
    root = ROOT / "mods/hoenn" / ("gen1-4-" + name)
    row = json.loads((root / "manifest.json").read_bytes())[ed]
    bps = (root / f"{ed}.bps").read_bytes()
    assert digest(source) == row["parent_sha256"] and digest(bps) == row["bps_sha256"]
    rom = apply(bps, source)
    assert digest(rom) == row["rom_sha256"]
    return rom


def compose(old, published, ed):
    assert digest(published) == expected_rom(ed)
    beach = patched(old, ed, "fachadas")
    delta = changed_bytes(beach, patched(old, ed, "vestibulos"))
    region = patched(published, ed, "regiao-continue")
    assert len(delta) == 12642 and delta.keys().isdisjoint(changed_bytes(published, region))
    image = bytearray(region)
    for offset, value in delta.items():
        assert image[offset] == beach[offset]
        image[offset] = value
    return image


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base210", type=Path)
    p.add_argument("base215", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    a.dest.mkdir(parents=True, exist_ok=True)
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        data = compose((a.base210 / name).read_bytes(), (a.base215 / name).read_bytes(), ed)
        print(ed, digest(data))
        with (a.dest / name).open("xb") as f:
            f.write(data)
