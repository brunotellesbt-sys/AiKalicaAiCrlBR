"""Confere a reprodução do reparo e o terreno do jogo nos hashes declarados."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from build import GROUPS, build

sys.path.insert(0, str(ROOT / "tools/unova"))
from bps import apply

SEAMS = ROOT / "Aqui/provas-gen1-4/ia3/fechamento"
sys.path.insert(0, str(SEAMS))
from auditar_rom import index


def verify(edition, parent_path, fixed_path):
    parent, fixed = parent_path.read_bytes(), fixed_path.read_bytes()
    hashes = json.loads((HERE / "validation.json").read_text())[edition]
    parent_hash = sha256(parent).hexdigest()
    base, entry = next(
        (k, e)
        for k, e in [("costa", hashes), ("loja", hashes["loja"]), ("rivais", hashes["rivais"])]
        if e["parent_sha256"] == parent_hash
    )
    assert sha256(fixed).hexdigest() == entry["rom_sha256"] and build(parent) == fixed
    if base == "costa":
        patch = (HERE / (edition + ".bps")).read_bytes()
        assert sha256(patch).hexdigest() == entry["patch_sha256"] and apply(patch, parent) == fixed
    with (SEAMS / "registro.tsv").open() as f:
        maps = list(csv.DictReader(f, delimiter="\t"))
    before = index(parent, maps, GROUPS)
    assert len(before) == 2047 and before == index(fixed, maps, GROUPS)
    print(f"{edition} · {base} · {len(before)} mapas com a mesma grade, conexões e warps")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("parent", type=Path)
    p.add_argument("fixed", type=Path)
    a = p.parse_args()
    verify(a.edition, a.parent, a.fixed)
