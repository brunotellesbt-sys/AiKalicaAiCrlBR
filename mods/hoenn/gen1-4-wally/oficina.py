"""Usar a API do Porymap 6.3.1 para aplicar as grades, inclusive as quinas."""

from collections import defaultdict
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def plan():
    tasks = defaultdict(list)
    for line in (HERE / "grade.tsv").read_text().splitlines()[1:]:
        lid, x, y, old, new = line.split()
        tasks[int(lid)].append((int(x), int(y), int(old, 16), int(new, 16)))
    return tasks


def apply(project, game):
    edit = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["edit"]
    paths = set()
    for lid, rows in plan().items():
        (name,) = [game.names[k] for k, v in game.lids.items() if v == lid]
        edit(project, lid, name, rows)
        paths.add(f"data/layouts/J{lid}/map.bin")
    return paths


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from campanha import Campaign
    from migrar import pair

    apply(Path(sys.argv[2]), Campaign(pair(Path(sys.argv[1]))["Normal"]))
