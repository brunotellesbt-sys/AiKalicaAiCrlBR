"""Confere todas as vagas vistas na varredura do #371 e as transições no mGBA."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "legado"
sys.path.insert(0, str(BASE))
from conferir_legado import EDITIONS, PP, RULES, TABLES, check_party, legal
from ensaiar import ROOT

MOD = ROOT / "mods/hoenn/gen1-4-quarto-golpe"
PHOTOS = {"magnemite": (22, 2837, 4), "voltorb": (2, 2837, 1),
          "shellder": (24, 3052, 2), "meditite": (6, 2215, 1)}


def vacancies(teams):
    # Derivar a lista dos dados do #371, independentemente da tabela do novo filtro.
    cases = {}
    for row in teams.values():
        for trainer, team in row.items():
            for pos, mon in enumerate(team, 1):
                sid, at, *slots = mon
                if slots[3] or not slots[2]:
                    continue
                for (idx, species, move), (level, alt) in RULES.items():
                    if (int(trainer), sid) == (idx, species) and at < level and alt in slots[:3]:
                        cases[idx, pos] = sid, level, alt, move
    assert len(cases) == 9 and len({idx for idx, _ in cases}) == 6
    return cases


def compare(case, before, after):
    sid, at = before[:2]
    assert after[:2] == before[:2]
    if not case or case[0] != sid or at < case[1]:
        assert after == before
        return False
    _, _, alt, original = case
    moves = check_party(after[2:], PP)
    assert len(set(moves)) == 4 and moves[3] == original and alt in moves[:3]
    assert original in before[2:6] and set(moves[:3]) <= legal(TABLES, sid, at)
    if sid == 81:
        assert moves == [129, 84, 33, 49]
    return True


def check(folder, ed):
    original = json.loads(gzip.decompress((BASE / f"equipes-{ed}.json.gz").read_bytes()))
    log = json.loads(gzip.decompress((folder / f"equipes-{ed}.json.gz").read_bytes()))
    meta = json.loads((MOD / "manifest.json").read_bytes())[ed]
    assert log["roms"] == [meta["parent_sha256"], meta["rom_sha256"]]
    assert log["roms"][0] == original["roms"][1] and log["save"] == original["save"]
    before, after = original["varredura_depois"], log["equipes"]
    cases = vacancies(before)
    changes = Counter()
    assert before.keys() == after.keys() == {str(n) for n in range(1, 101)}
    for n, row in before.items():
        assert len(row) == 73 and row.keys() == after[n].keys()
        for idx, team in row.items():
            for pos, (old, new) in enumerate(zip(team, after[n][idx], strict=True), 1):
                key = int(idx), pos
                if compare(cases.get(key), old, new):
                    changes[key] += 1
    assert changes.keys() == cases.keys() and sum(changes.values()) == 826

    limits = log["limites"]
    for (idx, pos), case in cases.items():
        sid, level, _, _ = case
        for at in (level-1, level):
            key = f"{idx}/{pos}/{at}"
            seed, old = limits["antes"][key]
            repeated, new = limits["depois"][key]
            assert seed == repeated and old[:2] == [sid, at]
            assert compare(case, old, new) == (at == level)
    for name, (n, idx, pos) in PHOTOS.items():
        for tag, teams in (("antes", before), ("depois", after)):
            assert log["resumos"][tag][name] == teams[str(n)][str(idx)][pos-1]
    print(ed, "9 integrantes, 18 limites, 7.300 equipes e 826 ajustes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    args = parser.parse_args()
    for edition in EDITIONS:
        check(args.folder, edition)
