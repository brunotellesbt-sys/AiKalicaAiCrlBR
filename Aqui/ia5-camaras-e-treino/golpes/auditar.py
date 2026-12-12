"""Compare the two #202 builds to the local design and a versioned Gen 9 snapshot."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "tools/hoenn"
sys.path.insert(0, str(TOOLS))
from audit_battle_database import decode_database

LAYOUT = dict(
    abi=[260, 148, 6, 1573, 4, 2, 68, 10, 14, 935],
    symbols=dict(gSpeciesInfo=0xAAF110, gMovesInfo=0xA8CAAC),
    priority_offset=20,
)
TYPES = "None Normal Fighting Flying Poison Ground Rock Bug Ghost Steel Mystery Fire Water Grass Electric Psychic Ice Dragon Dark Fairy".split()
CATEGORIES = ["Physical", "Special", "Status"]
COLUMNS = ["nivel", "maquina_tutor", "ovo"]
DB = TOOLS / "data/scarlet-violet-database.json"
NONLEVEL = TOOLS / "data/nonlevel-moves.json"
CATALOG = TOOLS / "catalog_metadata.json"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(rom, at, fmt):
    return struct.unpack_from("<" + fmt, rom, at)[0]


def extra(rom, sid, table):
    ptr = read(rom, table + sid * 4, "I") - 0x08000000
    assert 0 <= ptr < len(rom)
    moves = set()
    for offset in range(ptr, ptr + 4096, 2):
        m = read(rom, offset, "H")
        if m == 65535:
            return moves
        assert 0 < m < 935
        moves.add(m)
    raise ValueError(sid)


def extract(rom, catalog, reference, nonlevel):
    assert read(rom, 0x8CAB68, "H") == 493
    data = decode_database(rom, LAYOUT)
    tables = {}
    for s, row in catalog["species"].items():
        sid = int(s)
        dex = read(rom, 0xAAF110 + sid * 260 + 60, "H")
        assert dex == row["national_dex"]
        if not 1 <= dex <= 493:
            continue
        level = set(map(tuple, data["species"][sid]["learnset"]))
        taught = extra(rom, sid, 0xB4FC60)
        egg = extra(rom, sid, 0xB4E3CC)
        if s in reference["species"]:
            assert level == set(map(tuple, reference["species"][s]["learnset"])), sid
        assert taught == set(nonlevel[s]["teachable"]) and egg == set(nonlevel[s]["egg"]), sid
        tables[s] = (level, taught, egg)
    return tables, data["moves"]


def tab(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, rows[0].keys(), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: "-" if v == "" else v for k, v in r.items()} for r in rows)


def compare_moves(moves, reference, sv, out):
    rows = []
    diffs = []
    for key, match in sorted(sv.items()):
        mid, wanted = reference[key]
        current = moves[mid]
        native = dict(
            type=TYPES[current["type"]],
            category=CATEGORIES[current["category"]],
            **{f: current[f] for f in ("power", "accuracy", "pp", "priority")},
        )
        # Fixed and variable damage moves can have a nonzero engine coefficient.
        difference = [k for k in match if native[k] != match[k]]
        coefficient = (
            match["power"] == 0 and wanted.get("engine_power") == current["power"] and "power" in difference
        )
        if coefficient:
            difference.remove("power")
        if difference:
            diffs.append([key, difference])
        rows.append(
            dict(
                id=mid,
                golpe=key,
                **native,
                poder_sv=match["power"],
                coeficiente=int(coefficient),
                diferencas=",".join(f"{k}={match[k]}" for k in difference),
            )
        )
    tab(out / "golpes.tsv", rows)
    return dict(
        comparados=len(rows),
        categoria=Counter(r["category"] for r in rows),
        coeficientes=sum(r["coeficiente"] for r in rows),
        divergencias=diffs,
        fora_da_amostra=sorted(set(moves) - {r["id"] for r in rows}),
    )


def names(values, keys):
    return ",".join(
        f"{t[0]}@{keys.get(t[1], t[1])}" if isinstance(t, tuple) else str(keys.get(t, t))
        for t in sorted(values)
    )


def compare_species(tables, catalog, reference, sv, out, levels):
    rows = []
    keys = {mid: key for key, (mid, _) in reference.items()}
    counts = {f: Counter() for f in COLUMNS}
    assert set(tables) == set(sv)
    for sid, t in tables.items():
        pokemon = catalog["species"][sid]
        entry = sv[sid]
        row = dict(
            id=sid,
            dex=pokemon["national_dex"],
            especie=pokemon["name"],
            chave=entry.get("key", ""),
            grupo=entry["status"],
            geracao_local=levels.get(sid, {}).get("reference_generation", ""),
        )
        methods = (set(), set(), set())
        for name, tags in entry.get("methods", {}).items():
            mid = reference[name][0]
            for tag in tags:
                if tag[1] == "L":
                    methods[0].add((int(tag[2:]), mid))
                else:
                    methods[2 if tag[1] == "E" else 1].add(mid)
        for method, current, expected in zip(COLUMNS, t, methods, strict=True):
            row[method + "_rom"] = len(current)
            row[method + "_sv"] = row[method + "_ausentes"] = row[method + "_outros"] = ""
            if entry["status"] != "direto":
                continue
            missing = expected - current
            other = current - expected
            row[method + "_sv"] = len(expected)
            row[method + "_ausentes"] = names(missing, keys)
            row[method + "_outros"] = names(other, keys)
            counts[method].update(
                diretos=len(expected),
                ausentes=len(missing),
                outros=len(other),
                com_ausencias=int(bool(missing)),
                com_outros=int(bool(other)),
            )
        rows.append(row)
    tab(out / "repertorios.tsv", rows)
    return dict(
        ids=len(rows),
        numeros=len({r["dex"] for r in rows}),
        grupos=Counter(r["grupo"] for r in rows),
        principais=Counter(
            r["grupo"] for r in rows if str(catalog["canonical_species"][str(r["dex"])]) == r["id"]
        ),
        metodos=counts,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    snapshot = json.loads(args.snapshot.read_bytes())
    ref = json.loads(DB.read_bytes())
    catalog = json.loads(CATALOG.read_bytes())
    non = json.loads(NONLEVEL.read_bytes())["species"]
    reference = {m["key"]: (int(mid), m) for mid, m in ref["moves"].items()}
    builds = json.loads((ROOT / "mods/hoenn/gen1-4-area-paginas/manifest.json").read_bytes())
    result = dict(
        fonte=ref["provenance"]["commit"],
        snapshot=sha(args.snapshot),
        versao="0.11.2",
        entradas={p.name: sha(p) for p in (DB, NONLEVEL, CATALOG)},
        roms={},
    )
    previous = None
    for ed in ("Normal", "Hard"):
        base = args.base / f"{ed}.gba"
        result["roms"][ed] = sha(base)
        assert result["roms"][ed] == builds[ed]["rom_sha256"]
        tables, moves = extract(base.read_bytes(), catalog, ref, non)
        if previous is not None:
            assert previous == (tables, moves), "Resultados distintos por edição. Separar os relatórios."
        previous = tables, moves
    result["golpes"] = compare_moves(moves, reference, snapshot["moves"], args.out)
    result["repertorios"] = compare_species(
        tables, catalog, reference, snapshot["species"], args.out, ref["species"]
    )
    result["arquivos"] = {p: sha(args.out / p) for p in ("golpes.tsv", "repertorios.tsv")}
    (args.out / "auditoria.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
