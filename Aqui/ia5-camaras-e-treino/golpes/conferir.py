"""Check the two audits and decrypt the first party member in six archived saves."""

import csv
import gzip
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = ROOT / "tools/hoenn"
sys.path.insert(0, str(TOOLS))
from recover_ia6_avatar_saves import checksum, sections


def latest_slot(raw):
    slots = [sections(raw, i) for i in (0, 1)]
    return max(slots, key=lambda s: struct.unpack_from("<I", raw, s[0] + 4092)[0])


def moves(raw, position=(7, 13, 35, 74), species=None):
    start = latest_slot(raw)[1]
    assert checksum(raw, start) == struct.unpack_from("<H", raw, start + 4086)[0]
    assert struct.unpack_from("<hhBB", raw, start) == position
    mon = start + 568
    pid, owner = struct.unpack_from("<II", raw, mon)
    order = list(permutations(range(4)))[pid % 24]
    words = struct.unpack_from("<12I", raw, mon + 32)
    decoded = struct.pack("<12I", *(v ^ pid ^ owner for v in words))
    assert sum(struct.unpack("<24H", decoded)) & 0xFFFF == struct.unpack_from("<H", raw, mon + 28)[0]
    if species is not None:
        assert struct.unpack_from("<H", decoded, 12 * order.index(0))[0] & 2047 == species
    return list(struct.unpack_from("<4H4B", decoded, 12 * order.index(1)))


def read(file):
    with (HERE / file).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def check_party(slots, reference):
    assert len(slots) == 8
    moves = [m for m in slots[:4] if m]
    assert slots[:4] == moves + [0] * (4 - len(moves))
    assert slots[4:] == [reference[str(m)]["pp"] if m else 0 for m in slots[:4]]
    return moves


def check_learning(ed, log):
    evidence = json.loads(gzip.decompress((HERE / f"aprendizado-{ed}.json.gz").read_bytes()))
    assert evidence["rom"] == log["rom"] and evidence["semente"] == log["semente"]
    reference = json.loads((TOOLS / "data/scarlet-violet-database.json").read_bytes())
    catalog = json.loads((TOOLS / "catalog_metadata.json").read_bytes())["canonical_species"]
    assert set(evidence["especies"]) == set(map(str, range(1, 494)))
    total = 0
    for dex, record in evidence["especies"].items():
        assert catalog[dex] == record["id"]
        levels = reference["species"][str(record["id"])]["learnset"]
        assert set(record["criacao"]) == {"1", "5", "20", "50", "100"}
        for at, slots in record["criacao"].items():
            available = {m for level, m in levels if 0 < level <= int(at)}
            known = check_party(slots, reference["moves"])
            assert set(known) <= available and len(known) == min(4, len(available))
        expected = sorted((l, m) for l, m in levels if l > 1)
        found = sorted(
            (int(l), m)
            for l, slots in record["nivel"].items()
            for m in check_party(slots, reference["moves"])
        )
        assert found == expected, dex
        total += len(found)
        evolution = check_party(record["evolucao"], reference["moves"])
        assert sorted(evolution) == sorted(m for l, m in levels if l in (0, 100))
    assert total == 5075
    print(ed, "· 493 espécies, 2.465 criações e 5.075 ofertas por nível")
    return evidence["especies"]


def verify():
    audit = json.loads((HERE / "auditoria.json").read_bytes())
    base = json.loads((ROOT / "mods/hoenn/gen1-4-surf-v12/manifest.json").read_bytes())
    for name, digest in audit["entradas"].items():
        p = TOOLS / name if name == "catalog_metadata.json" else TOOLS / "data" / name
        assert sha256(p.read_bytes()).hexdigest() == digest
    for file, digest in audit["arquivos"].items():
        assert sha256((HERE / file).read_bytes()).hexdigest() == digest
    species = read("repertorios.tsv")
    assert {int(r["dex"]) for r in species} == set(range(1, 494))
    assert len(species) == len({r["id"] for r in species}) == 701
    direct = [r for r in species if r["grupo"] == "direto"]
    assert len(direct) == 396
    for column, counts in audit["repertorios"]["metodos"].items():
        assert sum(int(r[column + "_sv"]) for r in direct) == counts["diretos"]
        for suffix in ("ausentes", "outros"):
            entries = [r[column + "_" + suffix] for r in direct if r[column + "_" + suffix] != "-"]
            assert sum(len(x.split(",")) for x in entries) == counts[suffix]
    table = {row["golpe"]: row for row in read("golpes.tsv")}
    assert len(table) == 685 and [k for k, r in table.items() if r["diferencas"] != "-"] == ["strength"]
    learning = []
    with ZipFile(HERE / "saves.zip") as z:
        assert len(z.namelist()) == 6
        for ed in ("Normal", "Hard"):
            log = json.loads((HERE / f"{ed}.json").read_bytes())
            assert log["rom"] == base[ed]["rom_sha256"] == audit["roms"][ed]
            seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
            assert log["semente"] == sha256(seed.read_bytes()).hexdigest()
            for slot, (name, category) in enumerate(
                (("Waterfall", "Physical"), ("Rain Dance", "Status"), ("Surf", "Special"))
            ):
                record = log[name]
                row = table[name.lower().replace(" ", "")]
                assert row["category"] == category and int(row["id"]) == record["golpe"]
                before = record["antes"]
                assert before[slot] == record["golpe"] and before[2] == record["original"][2] == 57
                after = before.copy()
                after[4 + slot] -= 2
                trials = record["controles"]
                assert set(trials) == {"base", "ataque", "defesa", "ataque_especial", "defesa_especial"}
                for stat, trial in trials.items():
                    assert trial["pp"] == [before[4 + slot], after[4 + slot]]
                    assert trial["chuva"] == (category == "Status")
                    damage = trial["dano"]
                    ref = trials["base"]["dano"]
                    if category == "Status":
                        assert damage == 0
                    elif stat == ("ataque" if category == "Physical" else "ataque_especial"):
                        assert damage > ref > 0
                    elif stat == ("defesa" if category == "Physical" else "defesa_especial"):
                        assert 0 < damage < ref
                    else:
                        assert damage == ref
                raw = z.read(f"{ed}/{record['golpe']}.sav")
                assert sha256(raw).hexdigest() == record["save"]
                assert moves(raw) == after == record["apos_continue"]
            print(ed, "· 15 turnos e 3 baterias conferidos")
            learning.append(check_learning(ed, log))
    assert learning[0] == learning[1]


if __name__ == "__main__":
    verify()
