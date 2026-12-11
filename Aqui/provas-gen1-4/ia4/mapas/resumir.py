"""Join the per-edition observations to the 166 map IDs assigned to IA 4."""

import csv
import json

from portas import HERE, ROOT, ROMS


def evidence(edition):
    def read(name):
        data = json.loads((HERE / name).read_text())
        assert data["rom_sha256"] == ROMS[edition] and data["edition"] == edition
        return data

    rows = read(edition + ".json")["results"]
    rooms = {tuple(r["indices"]): r["map_id"] for r in rows}
    result = {r["map_id"]: "porta recíproca" for r in rows if r["status"] == "percurso"}
    for prefix, label in [
        ("dotted", "circuito Dotted Hole"),
        ("lost", "circuito Lost Cave"),
    ]:
        steps = read(f"{prefix}-{edition}.json")["trechos"]
        for leg in steps:
            for side in ("de", "para"):
                name = rooms.get(tuple(leg[side]))
                if name:
                    result.setdefault(name, label)
    for r in read(f"condicoes-{edition}.json")["results"]:
        assert (
            r["antes"]["status"] != "percurso" and r["depois"]["status"] == "percurso"
        ), r["map_id"]
        result[r["map_id"]] = "porta com condição preparada"
    for r in read(f"passagens-{edition}.json")["results"]:
        result[r["map_id"]] = "passagem específica"
    return result


if __name__ == "__main__":
    with (ROOT / "Aqui/redistribuicao-mapas-gen1-4.tsv").open() as f:
        reader = csv.DictReader(f, delimiter="\t")
        ids = {row["map_id"] for row in reader if row["responsavel_atual"] == "IA 4"}
    editions = {e: evidence(e) for e in ROMS}
    assert len(ids) == 166 and all(set(data) == ids for data in editions.values())
    with (HERE / "resumo.tsv").open("w") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["map_id", *editions])
        for name in sorted(ids):
            writer.writerow([name, *[data[name] for data in editions.values()]])
