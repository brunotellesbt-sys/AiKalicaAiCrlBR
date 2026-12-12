"""Check the two audits and decrypt the first party member in six archived saves."""

import csv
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


def moves(raw):
    slots = [sections(raw, i) for i in (0, 1)]
    slot = max(slots, key=lambda s: struct.unpack_from("<I", raw, s[0] + 4092)[0])
    start = slot[1]
    assert checksum(raw, start) == struct.unpack_from("<H", raw, start + 4086)[0]
    assert struct.unpack_from("<hhBB", raw, start) == (7, 13, 35, 74)
    mon = start + 568
    pid, owner = struct.unpack_from("<II", raw, mon)
    order = list(permutations(range(4)))[pid % 24]
    words = struct.unpack_from("<12I", raw, mon + 32)
    decoded = struct.pack("<12I", *(v ^ pid ^ owner for v in words))
    assert sum(struct.unpack("<24H", decoded)) & 0xFFFF == struct.unpack_from("<H", raw, mon + 28)[0]
    return list(struct.unpack_from("<4H4B", decoded, 12 * order.index(1)))


def read(file):
    with (HERE / file).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def verify():
    audit = json.loads((HERE / "auditoria.json").read_bytes())
    base = json.loads((ROOT / "mods/hoenn/gen1-4-area-paginas/manifest.json").read_bytes())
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


if __name__ == "__main__":
    verify()
