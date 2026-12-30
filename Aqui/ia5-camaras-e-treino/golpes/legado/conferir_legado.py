"""Reconciliar os registros do mGBA com as fontes e os limites de nível."""

from collections import Counter
import csv
import gzip
from io import StringIO
import json
import re
from runpy import run_path

from interacoes import HERE, EDITIONS, MOD, PP, SKETCH, digest, seed_path, verify
from conferir_manuais import NAMES, TABLES, check_party, legal, observations

PACK = run_path(str(MOD / "montar.py"))
MANIFEST = json.loads((MOD / "manifest.json").read_bytes())
RULES = {(idx, sid, m): (level, alt) for sid, m, alt, level, ids in PACK["rules"]() for idx in ids}
SOURCES = {(r["especie"], int(r["id_golpe"])): r for r in PACK["table"](HERE.parent / "manuais/origens.tsv")}
VICTREEBEL = {21: 47, 35: 1, 51: 23, 78: 17}
SPECIES = {v["especie"]: k for k, v in NAMES.items()}


def classify(sid, move):
    if sid == 235:
        assert move in SKETCH
        return "sketch", "Sketch", 1
    if sid == 71:
        return "linhagem", "Bellsprout/Weepinbell", VICTREEBEL[move]
    row = SOURCES[NAMES[sid]["especie"], move]
    if (sid, move) == (121, 61):
        assert row["fontes"] == "7V"
        return "transferencia", "7V", None
    tag = next(t for t in row["fontes"].split(",") if re.fullmatch(r"\dL\d+", t))
    return "historico", row["origem"] + "/" + tag, int(tag.split("L")[1])


def compare(idx, old, new, hits, kept):
    for before, after in zip(old, new, strict=True):
        sid, level, *slots = before
        moves = check_party(slots, PP)
        expected = list(moves)
        for pos, m in enumerate(moves):
            key = idx, sid, m
            if key not in RULES:
                continue
            limit, alt = RULES[key]
            assert limit == classify(sid, m)[2]
            if level >= limit:
                kept.add((sid, m))
                continue
            assert alt in legal(TABLES, sid, level) and alt not in moves
            expected[pos] = alt
            hits[key] += 1
        assert after[:2] == before[:2] and check_party(after[2:], PP) == expected, (idx, before, after)
        if expected != moves:
            assert len(set(expected)) == len(expected)
            if any(PP[str(m)]["category"] != 2 for m in moves):
                assert any(PP[str(m)]["category"] != 2 for m in expected), (idx, before, after)


def review(log):
    a, b = log["antes"], log["depois"]
    old, new = observations(a), observations(b)
    ids = {str(x[0]) for x in old}
    assert len(ids) == 73 and len(old) == 384 and len(new) == 345 and new < old
    hits, kept, names = Counter(), set(), {}
    for x, y in zip(a["cenarios"], b["cenarios"], strict=True):
        for (idx, name, mons), (i, who, result) in zip(x["equipes"], y["equipes"], strict=True):
            assert (idx, name) == (i, who)
            names[idx] = name
            compare(idx, mons, result, hits, kept)
    assert sum(hits.values()) == 39
    output, totals, pairs = StringIO(), Counter(), set()
    tsv = csv.writer(output, delimiter="\t", lineterminator="\n")
    tsv.writerow("registro nome posicao jogador especie nivel golpe fonte minimo decisao resultado".split())
    for case in sorted(old):
        idx, pos, name, m, level, at = case
        sid = SPECIES[name]
        pairs.add((sid, m))
        kind, source, limit = classify(sid, m)
        result = m
        if limit is not None and at < limit:
            assert case not in new and RULES[idx, sid, m][0] == limit
            result = RULES[idx, sid, m][1]
            kind = "substituido"
        else:
            assert case in new
        totals[kind] += 1
        tsv.writerow([idx, names[idx], pos, level, NAMES[sid]["chave"], at, PP[str(m)]["key"],
                      source, limit or "-", kind, PP[str(result)]["key"]])
    assert len(pairs) == 66 and {m for s, m in pairs if s == 235} == set(SKETCH)
    assert totals == dict(substituido=39, historico=266, sketch=60, linhagem=17, transferencia=2)

    hits, kept = Counter(), set()
    low, high = log["varredura_antes"], log["varredura_depois"]
    assert low.keys() == high.keys() == {str(n) for n in range(1, 101)}
    for n in low:
        assert low[n].keys() == high[n].keys() == ids
        for idx, team in low[n].items():
            compare(int(idx), team, high[n][idx], hits, kept)
            for sid, at, *slots in high[n][idx]:
                for m in slots[:4]:
                    if (sid, m) in pairs:
                        limit = classify(sid, m)[2]
                        assert not limit or at >= limit, (idx, sid, m, at)
    assert sum(hits.values()) == 559
    assert {(s, m) for _, s, m in hits} == kept == {(s, m) for _, s, m in RULES}
    return output.getvalue()


def check(folder=HERE):
    for ed in EDITIONS:
        verify(json.loads((folder / f"interacoes-{ed}.json").read_bytes()), ed)
        log = json.loads(gzip.decompress((folder / f"equipes-{ed}.json.gz").read_bytes()))
        assert log["roms"] == [MANIFEST[ed][k] for k in ("parent_sha256", "rom_sha256")]
        assert log["save"] == digest(seed_path(ed).read_bytes())
        assert review(log) == (folder / "decisoes.tsv").read_text()
        print(ed, "384 ocorrências, 73 registros, 39 trocas na amostra e 559 na varredura")


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provas", type=Path, nargs="?", default=HERE)
    check(parser.parse_args().provas)
