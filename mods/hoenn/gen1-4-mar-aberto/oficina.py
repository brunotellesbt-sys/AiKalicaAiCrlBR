"""Aplicar a grade via API do Porymap e conferir a releitura de cada bloco."""

from pathlib import Path
import sys
from runpy import run_path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign
from migrar import pair, export

edit = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["edit"]


def entries():
    from collections import defaultdict

    rows = defaultdict(list)
    for line in (HERE / "grade.tsv").read_text().splitlines()[1:]:
        name, x, y, old, new = line.split()
        rows[tuple(map(int, name.split(".")))].append((int(x), int(y), int(old, 16), int(new, 16)))
    return rows


def apply(base, project):
    raw = pair(base)
    game = Campaign(raw["Normal"])
    export(project, raw)
    for key, rows in entries().items():
        lid = game.lids[key]
        if list(game.lids.values()).count(lid) != 1:
            raise ValueError(f"Conferir layout J{lid}")
        edit(project, lid, game.names[key], rows)


if __name__ == "__main__":
    apply(*(Path(arg).resolve() for arg in sys.argv[1:]))
