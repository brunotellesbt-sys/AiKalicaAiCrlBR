"""Confere os IDs, os registros de percurso e os saves GBA arquivados."""

import csv
import hashlib
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from recover_ia6_avatar_saves import PAYLOAD, checksum, sections

OK = "ida, volta e Continue"
CRUZADOS = {
    "MAP_ROUTE1",
    "MAP_ROUTE116",
    "MAP_SLATEPORT_CITY",
    "MAP_VERMILION_CITY",
    "MAP_ONE_ISLAND",
    "MAP_LAVENDER_TOWN",
}
ORIGENS = {
    "Hoenn": ("Aqui/provas-ia2-gen1-4/Rustboro-Stone-Hard.sav", [1, 0, 0]),
    "Kanto": ("Aqui/ia6-kanto/saves/normal-insignia-de-brock.sav", [0, 1, 0]),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rows(path):
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate_save(raw, record):
    name = record["map_id"]
    check(len(raw) == 131072 and digest(raw) == record["save_sha256"], name)
    slots = [sections(raw, i) for i in range(2)]
    counters = [struct.unpack_from("<I", raw, slot[0] + 4092)[0] for slot in slots]
    check(abs(counters[0] - counters[1]) == 1, f"{name} · sequência de gravações")
    current = slots[counters.index(max(counters))]
    for i in (1, 2, 3):
        check(
            checksum(raw, current[i]) == struct.unpack_from("<H", raw, current[i] + 4086)[0],
            f"{name} · checksum do setor {i}",
        )
    block = b"".join(raw[current[i] : current[i] + PAYLOAD] for i in range(1, 5))
    location = list(struct.unpack_from("<hhBB", block))
    check(location == record["depois_continue"] + record["grupo_numero"], f"{name} · posição")
    progress = record["progresso"]
    party = []
    for i in range(block[564]):
        mon = 568 + 100 * i
        party.append([*struct.unpack_from("<II", block, mon), block[mon + 84]])
    check(party == progress["equipe"], f"{name} · identidade e nível da equipe")
    masks = []
    for base in (0xB5D, 0x1AB0, 0x1040):
        mask = sum(1 << i for i in range(8) if block[0x1E30 + (base + i) // 8] & (1 << ((base + i) % 8)))
        masks.append(mask)
    check(masks == progress["insignias"], f"{name} · insígnias")
    check(raw[current[0] + 30] & 7 == progress["texto"] == 2, f"{name} · texto FAST")
    avatar = struct.unpack_from("<H", block, 0x2198 + 2 * (0x405F - 0x4000))[0]
    check(avatar == progress["protagonista"], f"{name} · protagonista")


def distance(first, second):
    return sum(abs(a - b) for a, b in zip(first, second, strict=True))


def validate_edition(edition, manifest, roster, registry):
    path = HERE / f"{edition}.zip"
    actual_rom = json.loads((ROOT / f"mods/hoenn/gen1-4-atlas-campaign/{edition}-native.json").read_text())[
        "rom_sha256"
    ]
    check(
        manifest["rom_sha256"] == actual_rom and manifest["zip_sha256"] == digest(path.read_bytes()),
        edition,
    )
    outcomes = {}
    expected = set()
    primary = "Kanto" if edition == "Normal" else "Hoenn"
    with ZipFile(path) as archive:
        for group, ids, origin in (
            ("campo", roster.keys(), primary),
            ("cruzado", CRUZADOS, "Hoenn" if primary == "Kanto" else "Kanto"),
        ):
            checks = 0
            source, masks = ORIGENS[origin]
            seed_hash = digest((ROOT / source).read_bytes())
            for name in ids:
                prefix = f"{group}/{name}"
                expected.add(prefix + ".json")
                r = json.loads(archive.read(prefix + ".json"))
                row = roster[name]
                check(
                    (r["map_id"], r["mapa"], r["grupo_numero"])
                    == (name, row["mapa"], [int(row["grupo"]), int(row["numero"])]),
                    prefix,
                )
                check(
                    (r["edicao"], r["rom_sha256"], r["origem"], r["bateria"], r["bateria_sha256"])
                    == (edition, actual_rom, origin, source, seed_hash),
                    prefix,
                )
                check(r["progresso"]["insignias"] == masks and r["progresso"]["texto"] == 2, prefix)
                check(1 <= len(r["progresso"]["equipe"]) <= 6, prefix)
                if group == "campo":
                    check(row[edition] == r["estado"], prefix)
                if r["estado"] != OK:
                    check(
                        group == "campo"
                        and r["estado"] == "sem percurso confirmado"
                        and "save_sha256" not in r
                        and r["tentativas"] >= 0,
                        prefix,
                    )
                    continue
                trip = r["percurso"]
                check(
                    r["tentativas"] > 0
                    and tuple(trip["destino"]) in registry
                    and trip["destino"] != r["grupo_numero"],
                    prefix,
                )
                check(trip["tipo"] in {"porta", "divisa"} and trip["tecla"] in {16, 32, 64, 128}, prefix)
                check(
                    distance(trip["chegada"], trip["entrada"]) <= (trip["tipo"] == "porta")
                    and distance(trip["retorno"], trip["alvo"]) <= 1
                    and trip["retorno"] == r["depois_continue"],
                    prefix,
                )
                expected.add(prefix + ".sav")
                validate_save(archive.read(prefix + ".sav"), r)
                checks += 1
            outcomes[group] = checks
        check(len(archive.namelist()) == len(expected) and set(archive.namelist()) == expected, edition)
    check(outcomes == manifest["confirmados"], edition)
    print(
        f"{edition} · {outcomes['campo']}/{len(roster)} mapas e {outcomes['cruzado']} contraprovas com save"
    )


def main():
    source = [
        r for r in rows(ROOT / "Aqui/redistribuicao-mapas-gen1-4.tsv") if r["responsavel_atual"] == "IA 2"
    ]
    registry = {
        (int(r["grupo"]), int(r["numero"])): r["mapa"]
        for r in rows(ROOT / "Aqui/provas-gen1-4/ia3/fechamento/registro.tsv")
    }
    matrix = rows(HERE / "mapas.tsv")
    roster = {r["map_id"]: r for r in matrix}
    check(
        len(matrix) == len(source) == len(roster) == 144 and set(roster) == {r["map_id"] for r in source},
        "Lote IA 2",
    )
    for row in source:
        r = roster[row["map_id"]]
        check(
            r["categoria"] == row["categoria"] and registry[int(r["grupo"]), int(r["numero"])] == r["mapa"],
            r["map_id"],
        )
        check(r["prova_previa"] == "—" or (HERE / r["prova_previa"]).is_file(), r["map_id"])
        check((r["proxima_verificacao"] == "—") == (r["Normal"] == r["Hard"] == OK), r["map_id"])
    manifest = json.loads((HERE / "manifesto.json").read_text())
    for edition in ("Normal", "Hard"):
        validate_edition(edition, manifest[edition], roster, registry)


if __name__ == "__main__":
    main()
