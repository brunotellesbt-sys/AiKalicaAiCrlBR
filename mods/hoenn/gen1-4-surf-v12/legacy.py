"""Verify the pre-Lavender batteries and the two Atlas views on v12."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "Aqui/integracao-ia1-pos-166"))
from resgates_v11 import replay
from atlas_nativo import check

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("games", "bridge", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    results = {}
    for edition in ("Normal", "Hard"):
        rom = args.games / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        atlas = check(args.bridge, rom, edition, pilots=True)
        print(edition, "Atlas + Pokédex", flush=True)
        cases = replay(edition, args.bridge, rom, target=12)
        assert cases["rom_sha256"] == atlas["rom_sha256"]
        results[edition] = dict(**cases, atlas=atlas["telas"])
        print(edition, len(cases["casos"]), "saves", flush=True)
    args.output.write_text(json.dumps(results, indent=2) + "\n")
