"""Recheck the records, move sources and 12 batteries with Python's standard library."""

from collections import Counter
import csv
import gzip
import json
import struct
from zipfile import ZipFile

import efeitos
import equipes
from nativo import (
    APPLIANCES,
    DB,
    EDITIONS,
    HERE,
    NONLEVEL,
    ROOT,
    SIGNATURE,
    digest,
    expected_rom,
    families,
    matrix,
    probes,
)
from conferir import check_party, checksum, latest_slot, moves
from recover_ia6_avatar_saves import PAYLOAD
from historico import COLUMNS, describe

REF = json.loads(DB.read_bytes())
PP = REF["moves"]


def read_tsv(name):
    with (HERE / name).open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len({r["id"] for r in rows}) == len(rows)
    return {int(r["id"]): r for r in rows}


def sources():
    rows = matrix()
    other = json.loads(NONLEVEL.read_bytes())["species"]
    family = families()
    result = {}
    for sid in rows:
        # Unown letters and the two redundant Mothim IDs share the base list.
        origin = str(sid)
        if origin not in REF["species"]:
            assert rows[sid]["grupo"] == "sem_chave"
            origin = str(family[sid])
        level = set(map(tuple, REF["species"][origin]["learnset"]))
        entry = other[str(sid)]
        result[str(sid)] = level, set(entry["teachable"]), set(entry["egg"])
    return result


def verify_matrices(tables):
    rows = matrix()
    exc = read_tsv("excecoes.tsv")
    assert set(exc) == {k for k, v in rows.items() if v["grupo"] != "direto"}
    assert Counter(row["comparacao_L_propria"] for row in exc.values()) == dict(
        igual=155, sem_tabela=147, diferente=3
    )
    assert {k for k, r in exc.items() if r["comparacao_L_propria"] == "diferente"} == {1009, 1023, 1483}
    assert {k for k, r in exc.items() if r["so_revisao"] != "-" or r["so_rom"] != "-"} == {
        *range(1009, 1015),
        1023,
        1483,
        1487,
        1488,
    }
    names = {int(i): m["key"] for i, m in PP.items()}
    family = families()
    diffs = {}
    for sid, row in exc.items():
        base = family.get(sid, sid)
        assert row["especie"] == rows[sid]["especie"] and int(row["principal"]) == base
        assert row["grupo"] == rows[sid]["grupo"]
        a, b = tables[str(sid)], tables[str(base)]
        different = ",".join(k for k, l, r in zip(COLUMNS, a, b) if l != r)
        assert (different or "-") == row["difere_da_principal"]
        if different:
            fields = dict(id=str(sid), especie=row["especie"], principal=str(base))
            for k, left, right in zip(COLUMNS, a, b):
                fields[k + "_so_forma"] = describe(left - right, names)
                fields[k + "_so_principal"] = describe(right - left, names)
            diffs[sid] = fields
    assert len(diffs) == 23 and diffs == read_tsv("diferencas.tsv")
    outside = read_tsv("golpes.tsv")
    assert (
        sorted(outside)
        == json.loads((HERE.parent / "auditoria.json").read_bytes())["golpes"]["fora_da_amostra"]
    )
    assert Counter(row["grupo"] for row in outside.values()) == {
        "Past": 137,
        "LGPE": 13,
        "Unobtainable": 12,
        "Z": 35,
        "Max": 19,
        "G-Max": 33,
    }
    counts = [Counter() for _ in COLUMNS]
    for learn, tm, egg in tables.values():
        for cnt, values in zip(counts, ({m for _, m in learn}, tm, egg)):
            cnt.update(values)
    for mid, row in outside.items():
        assert all(int(row[k]) == cnt[mid] for cnt, k in zip(counts, COLUMNS))
    return outside


def legal(tables, sid, level):
    learn, taught, egg = tables[str(sid)]
    return (
        {m for at, m in learn if at <= level}
        | taught
        | egg
        | ({SIGNATURE[sid]} if sid in SIGNATURE else set())
    )


def verify_forms(log, tables):
    assert set(log["formas"]) == set(map(str, families()))
    for key, row in log["formas"].items():
        level = tables[key][0]
        assert str(row["id"]) == key and set(row["criacao"]) == {"1", "5", "20", "50", "100"}
        for at, slots in row["criacao"].items():
            known = check_party(slots, PP)
            available = {m for l, m in level if 0 < l <= int(at)}
            assert set(known) <= available and len(set(known)) == min(4, len(available))
        seen = [(int(l), m) for l, slots in row["nivel"].items() for m in check_party(slots, PP)]
        assert sorted(seen) == sorted((l, m) for l, m in level if l > 1)
        assert sorted(check_party(row["evolucao"], PP)) == sorted(m for l, m in level if l in (0, 100))
    expected = {}
    for sid, m, level in probes(tables):
        _, tm, egg = tables[str(sid)]
        item = expected.setdefault(
            f"{sid}/{m}", dict(maquina_tutor=int(m in tm), ovo=int(m in egg), chefe={})
        )
        item["chefe"][str(level)] = int(m in legal(tables, sid, level))
    assert log["consultas"] == expected and len(expected) == 1865
    assert sum(len(c["chefe"]) for c in expected.values()) == 2383


def verify_rosters(log, tables, outside):
    observed = Counter()
    totals = Counter()
    for row, setup in zip(log["casos"], equipes.cases(), strict=True):
        group, idx, loc, name, rank, size, level = setup
        assert (
            row["grupo"],
            row["registro"],
            row["mapa"],
            row["nome"],
            row["insignias"],
            *row["jogador"],
        ) == setup
        if group == "ginasio":
            assert len(row["equipe"]) == (2, 4, 5, 6, 6, 6, 6, 6)[rank]
        assert 1 <= len(row["equipe"]) <= 6
        totals[group] += len(row["equipe"])
        for mon in row["equipe"]:
            ids = check_party(mon["golpes"], PP)
            assert len(set(ids)) == 4 and 1 <= mon["nivel"] <= 100
            assert not mon["recusados"] and set(ids) <= legal(tables, mon["id"], mon["nivel"])
            observed.update(ids)
    assert totals == dict(ginasio=656, liga=64, encontro=162, rival=44)
    assert set(observed) & set(outside) == set(efeitos.MOVES)
    return {outside[i]["nome"]: observed[i] for i in efeitos.MOVES}


def verify_saves(log, z, ed):
    assert log["cancelamento"] == [84, 109, 268, 486, 30, 10, 20, 10]
    for index, (row, sid) in enumerate(zip(log["trocas"], [*APPLIANCES, 479], strict=True)):
        assert row["id"] == sid and row["local"] == [23, 9, 14, 0]
        data = z.read(f"{ed}/{sid}.sav")
        assert len(data) == 131072 and digest(data) == row["save"]
        slot = latest_slot(data)
        for start in slot.values():
            assert checksum(data, start) == struct.unpack_from("<H", data, start + 4086)[0]
        assert data[slot[1] + 568 + 84] == 20
        assert moves(data, tuple(row["local"]), sid) == row["golpes"]
        move = APPLIANCES.get(sid, 84)
        expected = [move, 109, 268, 486] if not index else [109, 268, 486, move]
        assert check_party(row["golpes"], PP) == expected
        key = struct.unpack_from("<H", data, slot[0] + 0xB4)[0]
        # The key items span two logical sectors, which can be physically separated.
        sb1 = b"".join(data[slot[i] : slot[i] + PAYLOAD] for i in (1, 2))
        bag = struct.iter_unpack("<HH", sb1[0xF10 : 0xF10 + 96 * 4])
        assert [n ^ key for i, n in bag if i == 694] == [1]


def read(ed, kind):
    name = f"{kind}-{ed}.json"
    raw = (
        gzip.decompress((HERE / (name + ".gz")).read_bytes())
        if kind in ("nativo", "equipes")
        else (HERE / name).read_bytes()
    )
    record = json.loads(raw)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    assert record["rom"] == expected_rom(ed) and record["semente"] == digest(seed.read_bytes())
    return record


def main():
    for name, expected in json.loads((HERE / "hashes.json").read_bytes()).items():
        assert digest((HERE / name).read_bytes()) == expected, name
    tables = sources()
    outside = verify_matrices(tables)
    with ZipFile(HERE / "rotom.zip") as z:
        assert len(z.namelist()) == 12
        for ed in EDITIONS:
            verify_forms(read(ed, "nativo"), tables)
            verify_saves(read(ed, "rotom"), z, ed)
            counts = verify_rosters(read(ed, "equipes"), tables, outside)
            efeitos.check(read(ed, "efeitos")["turnos"])
            print(ed, "· 208 formas, 6 saves, 192 equipes e 7 turnos", counts)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
