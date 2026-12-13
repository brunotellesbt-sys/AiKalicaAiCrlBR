"""Check before/after mGBA records against both the move sources and the compiled learnset order."""

import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

from ensaiar import HERE, MOD, PORTS, STEPS, EDITIONS, ROAD, seed_path, digest, install
from executar import INDICES, ROUTES, legal, sources
from conferir_torneio import tournament, HARDEN
from verificar import PP, check_party
from nativo import matrix, LAYOUT, decode_database

TABLES = sources()
NAMES = matrix()
MANIFEST = json.loads((MOD / "manifest.json").read_bytes())
# Species, desired moves for the two corrected parties. The generator can
# downgrade the species, in which case its own initial moves take precedence.
MANUAL = {(2320, 1, 171): [85, 330], (3055, 0, 33): [30, 40, 24, 43], (3055, 1, 30): [10, 40, 24, 44]}


def read(ed, suite):
    log = json.loads(gzip.decompress((HERE / f"{suite}-{ed}.json.gz").read_bytes()))
    meta = MANIFEST[ed]
    assert log["roms"] == [meta["parent_sha256"], meta["rom_sha256"]]
    assert log["save"] == digest(seed_path(ed).read_bytes())
    return log["antes"], log["depois"]


def category(m):
    return PP[str(m)]["category"]


def expected(idx, pos, old, db):
    sid, at, *slots = old
    manual = MANUAL.get((idx, pos, sid), check_party(slots, PP))
    future = legal(TABLES, sid, 100) - legal(TABLES, sid, at)
    keep = [0 if m in future else m for m in manual]
    if 0 not in keep:
        return keep
    candidates = [m for level, m in db["species"][sid]["learnset"] if 0 < level <= at]
    for i, m in enumerate(manual):
        if keep[i]:
            continue

        if sid == 320 and m == 55 and at < 6:
            assert 250 in legal(TABLES, sid, at) and 250 not in keep
            keep[i] = 250
            continue

        # max() retains the first tie, hence the reversed ROM order.
        def priority(move):
            return category(move) == category(m), category(move) != 2

        keep[i] = max((x for x in reversed(candidates) if x not in keep), key=priority, default=0)
    return [m for m in keep if m]


def compare(idx, pos, old, new, db):
    sid, at, *slots = new
    assert old[:2] == new[:2] and sid in NAMES and 1 <= at <= 100
    planned = expected(idx, pos, old, db)
    actual = check_party(slots, PP)
    assert planned == actual and actual and len(set(actual)) == len(actual), (idx, pos, old, new, planned)
    if any(category(m) != 2 for m in old[2:6] if m):
        assert any(category(m) != 2 for m in actual), (idx, sid, at, "sem ataque")
    return actual


def observations(report):
    issues = set()
    verdicts = {}
    for g, (loc, level) in zip(report["cenarios"], ROUTES, strict=True):
        assert (g["mapa"], g["nivel"]) == (loc, level)
        for idx, (i, _, team) in zip(INDICES, g["equipes"], strict=True):
            assert i == idx and 1 <= len(team) <= 6
            for pos, (sid, at, *s) in enumerate(team, 1):
                for m in set(check_party(s, PP)) - legal(TABLES, sid, at):
                    verdicts[f"{sid}/{at}/{m}"] = 0
                    issues.add((idx, pos, NAMES[sid]["especie"], m, level, at))
    assert verdicts == report["consultas"]
    return issues


def origins():
    with (HERE.parent / "torneio/revisar.tsv").open() as f:
        original = list(csv.DictReader(f, delimiter="\t"))
    with (HERE / "origens.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    cases = {}
    for old, new in zip(original, rows, strict=True):
        assert all(new[k] == v for k, v in old.items())
        assert (new["tratamento"] == "nivel") == (old["nivel_futuro"] != "-")
        for _, level in ROUTES:
            at = old[f"jogador_{level}"]
            if at == "-":
                continue
            key = (
                int(old["registro"]),
                int(old["posicao"]),
                old["especie"],
                int(old["id_golpe"]),
                level,
                int(at),
            )
            assert key not in cases
            cases[key] = new["tratamento"]
    assert Counter(cases.values()) == dict(
        nivel=371, corrigido=10, historico=315, pre_evolucao=10, sketch=60
    )
    return cases


def teams(ed, db):
    old, new = read(ed, "banco")
    cases = origins()
    assert observations(old) == set(cases)
    left = observations(new)
    assert left == {k for k, v in cases.items() if v not in ("nivel", "corrigido")}
    assert len({k[0] for k in left}) == 73
    changed = []
    fewer = total = harden = 0
    for a, b in zip(old["cenarios"], new["cenarios"], strict=True):
        for first, last in zip(a["equipes"], b["equipes"], strict=True):
            idx, name, before = first
            assert last[:2] == [idx, name]
            for pos, (x, y) in enumerate(zip(before, last[2], strict=True)):
                actual = compare(idx, pos, x, y, db)
                total += 1
                if x[0] == 11:
                    assert x[2:] == y[2:] == HARDEN
                    harden += 1
                if x != y:
                    fewer += int(len(actual) < len(check_party(x[2:], PP)))
                    changed.append([idx, name, a["nivel"], pos + 1, x[0], x[1], *x[2:6], *y[2:6]])
    assert total == 12369 and len(changed) == 234 and len({r[0] for r in changed}) == 119 and fewer == 63
    assert harden == 17
    return changed


def boundaries(ed, db):
    a, b = read(ed, "limites")
    assert a["portos"] == b["portos"] and set(a["portos"]) == set(map(str, STEPS))
    assert all(len(v) == len(PORTS) == 16 for v in b["portos"].values())
    assert a["metapod"] == b["metapod"] == [HARDEN] * 100
    assert set(a["estrada"]) == set(b["estrada"]) == set(map(str, range(1, 101)))
    for key, teams in b["estrada"].items():
        for (idx, _), before, after in zip(ROAD, a["estrada"][key], teams, strict=True):
            for pos, (x, y) in enumerate(zip(before, after, strict=True)):
                known = compare(idx, pos, x, y, db)
                assert set(known) <= legal(TABLES, y[0], y[1])
    lucas = [row[2][0] for row in b["estrada"].values()]
    assert len(b["lucas"]) == 96
    for old, new in zip(a["lucas"], b["lucas"], strict=True):
        assert old[:1] == [320] and old[2:6] == [150, 55, 0, 0]
        compare(2536, 0, old, new, db)
    lucas.extend(b["lucas"])
    assert set(range(1, 13)) <= {mon[1] for mon in lucas}
    for sid, level, *slots in lucas:
        assert sid == 320 and slots[:4] == [150, 250 if level < 6 else 310 if level < 12 else 55, 0, 0]
    assert b["estrada"]["40"][0][1][:6] == [171, 40, 85, 330, 0, 0]
    assert b["estrada"]["40"][1][0][:6] == [33, 38, 30, 40, 24, 43]
    assert b["estrada"]["40"][1][1][:6] == [30, 37, 10, 40, 24, 44]


def friendship(ed):
    before, after = read(ed, "pwt")
    tournament({"base": before, "corrigida": after})
    log = json.loads((HERE / f"amizade-{ed}.json").read_bytes())
    assert log["rom"] == MANIFEST[ed]["rom_sha256"] and log["save"] == digest(seed_path(ed).read_bytes())
    mon = next(members for i, _, _, members in after["equipes"] if i == 16)[5][0]
    assert mon[:3] == [428, 50, 218] and log["whitney"] == dict(equipe=mon, amizade=0)
    rows = log["turnos"]
    assert [row["amizade"] for row in rows] == [0, 128, 255]
    assert all(row["pp"] == [20, 18] for row in rows)
    assert [r["dano"] for r in rows] == [60, 30, 1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base228", type=Path)
    p.add_argument("--roms", type=Path)
    p.add_argument("--tabela", type=Path)
    a = p.parse_args()
    ref = json.loads((MOD.parent / "gen1-4-golpes-iniciais/rivais/manifest.json").read_bytes())
    if a.base228 and not a.roms:
        p.error("--base228 exige --roms")
    result = []
    for ed in EDITIONS:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        meta = MANIFEST[ed]
        assert meta["parent_sha256"] == ref[ed]["rom_sha256"]
        assert digest((MOD / f"{ed}.bps").read_bytes()) == meta["bps_sha256"]
        if a.roms:
            raw = (a.roms / name).read_bytes()
            assert digest(raw) == meta["rom_sha256"]
            if a.base228:
                assert install((a.base228 / name).read_bytes(), ed) == raw
            db = decode_database(raw, LAYOUT)
        else:
            # Only the ordered positive levels used by the replacements are
            # needed for replay on checkouts that have newer downloads.
            db = {
                "species": {
                    int(k): {"learnset": v}
                    for k, v in json.loads((HERE / "ordem.json").read_bytes()).items()
                }
            }
        changed = teams(ed, db)
        if a.roms:
            level_rows = {
                str(k): db["species"][k]["learnset"]
                for k in sorted({r[4] for r in changed} | {30, 33, 171, 344, 111, 20, 28})
            }
            assert json.loads(json.dumps(level_rows)) == json.loads((HERE / "ordem.json").read_bytes())
        if result:
            assert result == changed
        result = changed
        boundaries(ed, db)
        friendship(ed)
        print(
            ed,
            "5.220 equipes, 300 casos de Dianne, Owen e Lucas, 64 de portos, 61 adversários do PWT e 3 turnos",
        )
    text = "registro\tnome\tjogador\tposicao\tid_especie\tnivel\tantes1\tantes2\tantes3\tantes4\tdepois1\tdepois2\tdepois3\tdepois4\n"
    text += "".join("\t".join(map(str, r)) + "\n" for r in result)
    if a.tabela:
        a.tabela.write_text(text)
    else:
        assert text == (HERE / "mudancas.tsv").read_text()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
