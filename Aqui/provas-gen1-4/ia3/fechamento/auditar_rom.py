"""Confere terreno, conexões e colisões nas entradas compiladas de duas ROMs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[3] / "mods/hoenn/atlas-reef-seams"
GBA = 0x08000000


def index(data, registry, table):
    def ptr(at):
        return struct.unpack_from("<I", data, at)[0] - GBA

    records = {}
    for row in registry:
        g, n = int(row["grupo"]), int(row["numero"])
        header = ptr(ptr(table + g * 4) + 4 * n)
        layout, events, connections = ptr(header), ptr(header + 4), ptr(header + 12)
        w, h = struct.unpack_from("<ii", data, layout)
        assert (w, h) == (int(row["largura"]), int(row["altura"]))
        grid = data[ptr(layout + 12):ptr(layout + 12) + 2 * w * h]
        links, warps = [], []
        if connections >= 0:
            count = struct.unpack_from("<I", data, connections)[0]
            for i in range(count):
                links.append(struct.unpack_from("<IiBB", data, ptr(connections + 4) + 12 * i))
        if events >= 0:
            for i in range(data[events + 1]):
                warps.append(struct.unpack_from("<hhBBBB", data, ptr(events + 8) + 8 * i))
        records[g, n] = (hashlib.sha256(grid).hexdigest(), links, warps,
                         sum((word & 0xc00) == 0 for word, in struct.iter_unpack("<H", grid)))
    return records


def audit(parent, candidate):
    digest = lambda data: hashlib.sha256(data).hexdigest()
    records = json.loads((MOD / "validation.json").read_text())
    source_hash = digest(parent)
    family, ed, entry = next((fam, ed, entry) for fam, entries in records.items()
                             for ed, entry in entries.items() if entry["parent"] == source_hash)
    assert digest(candidate) == entry["sha256"]
    registry = list(csv.DictReader((HERE / "registro.tsv").open(), delimiter="\t"))
    table = 0x1516b80 + entry.get("data_shift", 0)
    current = index(candidate, registry, table)
    assert len(registry) == len(current) == 2047 and current == index(parent, registry, table)
    inbound = set()
    for _, links, warps, _ in current.values():
        inbound.update((g, n) for _, _, g, n in links)
        inbound.update((g, n) for _, _, _, _, n, g in warps)
    counts = {"retirado": 0, "bloqueado": 0, "prototipo": 0}
    for row in csv.DictReader((HERE.parent / "triagem.tsv").open(), delimiter="\t"):
        key = int(row["grupo"]), int(row["numero"])
        _, links, warps, free = current[key]
        if row["situacao"] == "retirado_do_mundo_ativo":
            kind = "retirado"
        elif row["mapa"] == "JourneyHoennCrossing":
            kind = "prototipo"
            assert free == 880
        elif row["situacao"] == "sem_caminho_estatico" and not int(row["celulas_sem_bloqueio_de_colisao_no_layout"]):
            kind = "bloqueado"
            assert free == 0
        else:
            continue
        assert not links and not warps and key not in inbound, row["mapa"]
        counts[kind] += 1
    assert list(counts.values()) == [273, 74, 1]
    protected = {}
    if entry.get("profile") == "atlas-v10":
        atlas = json.loads((MOD.parent / "atlas-approved-routes/validation.json").read_text())
        for name, block in atlas["builds"]["4"]["blocks"].items():
            start, size = block["offset"], block["size"]
            assert digest(candidate[start:start + size]) == block["sha256"], name
        protected["blocos_atlas_v10"] = len(atlas["builds"]["4"]["blocks"])
    if entry.get("profile") == "gen1-4-joint":
        for start, end in ((0x150825c, 0x1508264), (0x150e558, 0x150e560), (0x1ff0000, 0x1ff1066)):
            assert candidate[start:end] == parent[start:end]
        protected["intervalos_do_capitulo"] = 3
    return dict(familia=family, edicao=ed, sha256=entry["sha256"], mapas=len(current), **counts, **protected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("candidata", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.entrada.read_bytes(), args.candidata.read_bytes()), ensure_ascii=False))
