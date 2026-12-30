"""Inventário de divisas: Porymap atual × pares de câmera do #154 × percurso do #363."""

import csv
import gzip
import itertools
import json
import struct
import sys
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from gen1_4_downloads import rom_at_layer

OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
DIRECTIONS = {"up": "N", "down": "S", "left": "O", "right": "L"}
GROUPS = ("Sea", "Scene", "Coast", "Cave", "Dive")
EDITIONS = ("Normal", "Hard")


def pairs(steps):
    for a, b in itertools.pairwise(steps):
        if b[0] in ("U", "D", "L", "R") and a[1:3] != b[1:3]:
            yield (*a[1:5], *b[1:5])


def archived_steps(edition, folder, layer="gen1-4-lendas", report="trajeto.json"):
    with ZipFile(folder / f"{edition}.zip") as z:
        record = json.loads(z.read(report))
        rom = rom_at_layer(ROOT, edition, layer)
        assert sha256(rom).hexdigest() == record["rom"], edition
        for name, digest in record.get("saves", {}).items():
            assert sha256(z.read(name + ".sav")).hexdigest() == digest
        assert z.testzip() is None
        for *_, name in record["passos"]:
            if name:
                assert name + ".png" in z.namelist()
        return record["passos"]


def crossings():
    paths = []
    for edition in EDITIONS:
        steps = archived_steps(edition, HERE)
        assert {tuple(s[1:5]) for s in steps if s[0] == "SAVE/Continue"} == {
            (90, 80, 1, 1),
            (90, 89, 0, 0),
        }
        assert {(90, 80, 0, 0), (90, 80, 1, 0)} <= {tuple(s[1:5]) for s in steps}
        assert {s[3] for s in steps if s[1:3] == [95, 48]} == set(range(24))
        for sub in ("campo", "ilhas"):
            steps.extend(
                archived_steps(
                    edition,
                    ROOT / "mods/hoenn/gen1-4-orla14/provas" / sub,
                    "gen1-4-orla14",
                    "campo.json",
                )
            )
        paths.append(steps)
        dives = archived_steps(edition, HERE / "mergulho")
        for area in [(92, 14), (93, 67), (93, 79), (94, 26), (94, 55)]:
            local = [s for s in dives if tuple(s[1:3]) == area]
            assert {s[-1].split("-")[-1] for s in local if s[-1]} >= set("ULRD")
            assert {(x, y) for x in range(9, 14) for y in range(9, 12)} <= {
                tuple(s[3:5]) for s in local
            }
    assert paths[0] == paths[1]
    moves = set(pairs(paths[0]))
    neighbors = {(90, 80), (90, 89), (90, 85), (90, 92), (90, 98), (95, 49)}
    assert {p[4:6] for p in moves if p[:2] == (95, 48)} == neighbors
    assert {p[:2] for p in moves if p[4:6] == (95, 48)} == neighbors
    return moves


def caves(ids, maps, grid):
    # A prova de campo é a do #213. Confirmar os extremos da caminhada e
    # a ligação da porta, sem confundir terreno livre com um teste em jogo.
    for edition in EDITIONS:
        source = ROOT / f"Aqui/provas-gen1-4/ia4/fachadas/{edition}.json"
        cases = json.loads(source.read_text())["cases"]
        assert {c["route"]["island"] for c in cases} == set(range(18))
        for case in cases:
            r = case["route"]
            number = r["island"]
            key = f"MAP_JOURNEYATLASCAVE{number:02}"
            assert ids[key] == tuple(r["map"])
            (warp,) = maps[key][1]["warp_events"]
            dest = warp["dest_map"]
            # Após a mudança de Moon-Dream para Lavender, a ilha de Five leva a Shaymin.
            expect = (98, 44) if number == 13 else tuple(r["inside"])
            assert ids[dest] == expect, key
            back = maps[dest][1]["warp_events"][int(warp["dest_warp_id"])]
            assert back["dest_map"] == key and int(back["dest_warp_id"]) == 0, key
            x, y = r["surf"]
            u, v = r["door"][:2]
            assert (u, v) == (warp["x"], warp["y"])
            blocks = grid(key)
            assert blocks[y][x] == 0x112B, key
            assert all(blocks[i][x] >> 10 == 12 for i in range(v + 1, y)), key
            assert all(
                blocks[v + 1][i] >> 10 == 12 for i in range(min(u, x), max(u, x) + 1)
            ), key
    print("18 fachadas: desembarque, corredor e portas recíprocas conferidos na grade.")


def historic():
    source = ROOT / "Aqui/provas-gen1-4/ia3/fechamento/divisas-154-corrigida.json.gz"
    with gzip.open(source) as f:
        data = json.load(f)
    records = []
    for edition in EDITIONS:
        seen = set()
        for r in data[edition]:
            a, b = (r["m"], *r["a"]), (r["b"], *r["e"])
            seen.update(((a, b), (b, a)))
        records.append(seen)
    return records[0] & records[1]


def edge(grid, direction):
    w, h = len(grid[0]), len(grid)
    if direction in ("up", "down"):
        return [(x, 0 if direction == "up" else h - 1) for x in range(w)]
    return [(0 if direction == "left" else w - 1, y) for y in range(h)]


def survey(project):
    layouts = {
        r["id"]: r
        for r in json.loads(project.read("data/layouts/layouts.json"))["layouts"]
    }
    maps = {
        d["id"]: (n.split("/")[2], d)
        for n in project.namelist()
        if n.endswith("/map.json")
        for d in [json.loads(project.read(n))]
    }
    ids = {}
    for row in (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines():
        g, n, _, k = row.split("\t")
        if k in maps:
            ids[k] = (int(g), int(n))

    @lru_cache(None)
    def grid(key):
        layout = layouts[maps[key][1]["layout"]]
        return list(
            struct.iter_unpack(
                f"<{layout['width']}H", project.read(layout["blockdata_filepath"])
            )
        )

    # A projeção da mata de J505 não pode tomar os dois pontos de Surf de J1201.
    assert grid("MAP_JOURNEYATLASSEA080")[0] == (0x112B, 0x112B), "Sea080 (0,0) e (1,0)"
    assert grid("MAP_JOURNEYATLASSEA091") == [(0x112B,) * 24], "Sea091 em y=0"
    caves(ids, maps, grid)
    active = {
        n
        for n, d in maps.values()
        if n.startswith("JourneyAtlasSea") and d["connections"]
    }
    assert len(active) == 388 and not any(
        f"JourneyAtlasSea{i}" in active for i in range(455, 459)
    )
    refs = ROOT / "mods/hoenn/atlas-route-pruning/evidence/navigation.json"
    barriers = json.loads(refs.read_text())["reef_bumps"]
    by_name = {n: k for k, (n, d) in maps.items()}
    for test in barriers:
        name, x, y = test["blocked"]
        assert grid(by_name[name])[y][x] & 0xC00, test["case"]
    print(
        len(active), "mares com conexão,", len(barriers), "limites H/J/K com colisão."
    )
    old, new = historic(), crossings()
    for key, (name, data) in sorted(maps.items(), key=lambda t: t[1][0]):
        if not name.startswith(tuple("JourneyAtlas" + g for g in GROUPS)):
            continue
        for conn in data["connections"] or ():
            dest, dr, offset = conn["map"], conn["direction"], conn["offset"]
            other, target = maps[dest]
            reverse = OPPOSITE[dr]
            assert {"map": key, "direction": reverse, "offset": -offset} in target[
                "connections"
            ], (name, conn)
            a, b = grid(key), grid(dest)
            border = edge(b, reverse)
            coords = [
                (p, border[i - offset])
                for i, p in enumerate(edge(a, dr))
                if 0 <= i - offset < len(border)
            ]
            assert coords, (name, conn)
            # bits 10–11: colisão zero. Bits 12–15: elevação 1.
            # Não inferir o comportamento do tile, a espuma ou a passagem a partir desses bits.
            water = [
                (p, q)
                for p, q in coords
                if a[p[1]][p[0]] >> 10 == b[q[1]][q[0]] >> 10 == 4
            ]
            prev = [(p, q) for p, q in coords if ((name, *p), (other, *q)) in old]
            test = [(p, q) for p, q in coords if (*ids[key], *p, *ids[dest], *q) in new]

            def point(items):
                return " / ".join(f"{x},{y}→{u},{v}" for (x, y), (u, v) in items)

            yield [
                name,
                DIRECTIONS[dr],
                other,
                offset,
                len(coords),
                len(water),
                point((water or coords)[:1]),
                point(prev),
                point(test),
            ]


if __name__ == "__main__":
    with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as project:
        rows = list(survey(project))
    with (HERE / "divisas.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "Origem",
                "Rumo",
                "Destino",
                "Deslocamento",
                "Extensão",
                "Pares livres alt. 1",
                "Referência",
                "Par #154",
                "Passo #363",
            ]
        )
        writer.writerows(
            [value if value != "" else "—" for value in row] for row in rows
        )
    print(
        len(rows),
        "sentidos. Com par anterior:",
        sum(bool(r[7]) for r in rows),
        "Com passo nas duas edições:",
        sum(bool(r[8]) for r in rows),
    )
    print(
        Counter(
            next(g for g in GROUPS if r[0].startswith("JourneyAtlas" + g)) for r in rows
        )
    )
