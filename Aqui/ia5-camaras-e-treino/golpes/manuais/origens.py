"""Match the 766 original observations to the project's pinned learnset sources."""

import argparse
import csv
from pathlib import Path
from ensaiar import HERE
from verificar import REF
from historico import sources, normalize
from nativo import matrix


def lineage(data, key, move):
    seen = set()
    while key:
        assert key not in seen
        seen.add(key)
        info = data["learnsets"].get(key, {}).get("learnset", {})
        if move in info:
            return key, ",".join(info[move])
        key = normalize(data["pokedex"][key].get("prevo", ""))
    return "-", "-"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    data = sources(a.data, REF)
    species = {r["especie"]: r["chave"] for r in matrix().values()}
    with (HERE.parent / "torneio" / "revisar.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    extra = ["tratamento", "origem", "fontes"]
    with a.dest.open("w") as f:
        w = csv.DictWriter(f, fieldnames=[*rows[0], *extra], delimiter="\t", lineterminator="\n")
        w.writeheader()
        for row in rows:
            key = species[row["especie"]]
            origin, tags = lineage(data, key, row["golpe"])
            if row["nivel_futuro"] != "-":
                kind = "nivel"
            elif origin == key:
                kind = "historico"
            elif origin != "-":
                kind = "pre_evolucao"
            elif key == "smeargle":
                kind = "sketch"
            else:
                assert row["registro"] in ("2320", "3055")
                kind = "corrigido"
            w.writerow(dict(**row, tratamento=kind, origem=origin, fontes=tags))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
