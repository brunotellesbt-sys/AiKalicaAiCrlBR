"""Reconcile the 385 trainer flags with the full Gen 9 pre-evolution chain."""

import argparse
from collections import Counter, defaultdict
import csv
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from conferir_manuais import HERE, EDITIONS, observations, origins, read
from ensaiar import ROOT, campaign, cup, limits, digest, seed_path, context, sample
from origens import REF, matrix, normalize, sources

TABLE = HERE / "linhagem-248.tsv"
PROFILE = ROOT / "mods/hoenn/gen1-4-pallet-rota115/manifest.json"
FIELDS = "especie golpe id_golpe classe fontes_sv registros ocorrencias compativeis_por_nivel antecipadas".split()


def ancestry(data, species, move):
    # Keep walking even if this species has an older source (e.g. Victreebel 7V).
    found = []
    seen = set()
    while species:
        assert species not in seen
        seen.add(species)
        learnset = data["learnsets"].get(species, {}).get("learnset", {})
        for tag in learnset.get(move, []):
            if tag.startswith("9"):
                assert tag.startswith("9L") and tag[2:].isdigit(), (species, move, tag)
                found.append(f"{species}/{tag}")
        species = normalize(data["pokedex"][species].get("prevo", ""))
    return ",".join(found)


def classify(data, key, move):
    info = data["moves"][move]
    if info.get("isNonstandard") == "Past":
        return "anterior", "-"
    assert not info.get("isNonstandard")
    if key == "smeargle":
        assert "9L1" in data["learnsets"][key]["learnset"]["sketch"]
        assert not info.get("flags", {}).get("nosketch")
        return "avaliar_sketch", "sketch/9L1"
    tags = ancestry(data, key, move)
    return ("linhagem", tags) if tags else ("sem_fonte_9", "-")


def affected():
    cases = {k for k, v in origins().items() if v in ("historico", "pre_evolucao", "sketch")}
    for ed in EDITIONS:
        assert observations(read(ed, "banco")[1]) == cases
    by_pair = defaultdict(list)
    for idx, slot, sid, move, player, level in sorted(cases):
        by_pair[sid, move].append((idx, slot, player, level))
    assert len(cases) == 385 and len(by_pair) == 66 and len({k[0] for k in cases}) == 73
    return by_pair


def results(pairs, reference):
    names = {r["especie"]: r["chave"] for r in matrix().values()}
    for (sid, mid), cases in sorted(pairs.items()):
        species, move = names[sid], REF["moves"][str(mid)]["key"]
        group, tags = reference(species, move)
        ok = early = 0
        if group == "linhagem":
            minimum = min(int(t.split("/9L")[1]) for t in tags.split(","))
            ok = sum(level >= minimum for *_, level in cases)
            early = len(cases) - ok
            if early:
                assert (species, move, minimum) == ("victreebel", "slam", 47)
                assert [r for r in cases if r[-1] < minimum] == [(3358, 2, 40, 37)]
        ids = ",".join(str(i) for i in sorted({i for i, *_ in cases}))
        yield list(map(str, (species, move, mid, group, tags, ids, len(cases), ok, early)))


def check(pairs, folder=None):
    with TABLE.open() as f:
        header, *table = csv.reader(f, delimiter="\t")
    assert header == FIELDS and len(table) == len(pairs)
    index = {(s, m): (group, tags) for s, m, _, group, tags, *_ in table}
    assert table == list(results(pairs, lambda s, m: index[s, m]))
    if folder:
        data = sources(folder, REF)
        assert table == list(results(pairs, lambda s, m: classify(data, s, m)))
    totals = Counter()
    for row in table:
        totals[row[3]] += int(row[6])
    assert totals == dict(anterior=286, avaliar_sketch=57, sem_fonte_9=24, linhagem=18)
    assert sum(int(r[7]) for r in table) == 17 and sum(int(r[8]) for r in table) == 1
    assert index["victreebel", "acid"] == ("linhagem", "weepinbell/9L24,bellsprout/9L23")
    assert index["smeargle", "dizzypunch"] == ("anterior", "-")
    print("385 ocorrências por edição em 73 registros e 66 pares de espécie e golpe.")


def nicolas():
    # The two replayed editions produced the same rows. Index 0 means player level 1.
    rows = json.loads((HERE / "nicolas-248.json").read_bytes())
    assert len(rows) == 100 and all(len(mon) == 10 for mon in rows)
    early = [
        (at, mon[1])
        for at, mon in enumerate(rows, 1)
        if mon[0] == 71 and 21 in mon[2:6] and mon[1] < 47
    ]
    assert early == [(level + 3, level) for level in range(30, 47)]
    for at, level in ((40, 37), (49, 46), (50, 47), (56, 53), (57, 54), (100, 95)):
        assert rows[at - 1] == [71, level, 75, 51, 79, 21, 25, 30, 15, 20]
    return rows


def replay_boundary(lib, roms):
    from batalha import FIELD, Run, Services

    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    hashes = json.loads(PROFILE.read_text())
    for ed in EDITIONS:
        rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        assert digest(rom.read_bytes()) == hashes[ed]["rom_sha256"]
        with TemporaryDirectory() as tmp:
            run = Run(core, rom, seed_path(ed), Path(tmp), FIELD)
            try:
                svc = Services(run)
                for at, expected in enumerate(nicolas(), 1):
                    context(svc, 0x2513, 0, 1, at)
                    assert sample(svc, 3358, "NICOLAS")[1] == expected, (ed, at)
            finally:
                core.stop()
        print(ed, "Nicolas 3358, posição 2, 100 níveis conferidos.")


def replay(lib, roms):
    from batalha import FIELD, Run, Services

    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    hashes = json.loads(PROFILE.read_text())
    for ed in EDITIONS:
        rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        raw = rom.read_bytes()
        assert digest(raw) == hashes[ed]["rom_sha256"]
        for suite, test in (
            ("banco", lambda svc: campaign(svc, raw)),
            ("limites", limits),
            ("pwt", cup),
        ):
            with TemporaryDirectory() as tmp:
                run = Run(core, rom, seed_path(ed), Path(tmp), FIELD)
                try:
                    assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2
                    # Normalize integer keys as in the archived JSON.
                    assert json.loads(json.dumps(test(Services(run)))) == read(ed, suite)[1], (
                        ed,
                        suite,
                    )
                finally:
                    core.stop()
            print(ed, suite, "idêntico à prova do #230", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dados", type=Path, help="Pasta data do Showdown na revisão indicada no guia")
    p.add_argument("--lib", type=Path, help="Biblioteca do mGBA para repetir os três ensaios")
    p.add_argument("--roms", type=Path, default=ROOT / "roms")
    args = p.parse_args()
    check(affected(), args.dados)
    nicolas()
    if args.lib:
        replay_boundary(args.lib, args.roms)
        replay(args.lib, args.roms)
