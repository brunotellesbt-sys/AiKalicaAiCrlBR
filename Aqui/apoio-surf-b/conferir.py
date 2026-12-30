"""Conferência offline das provas de campo entregues, sem regravar ZIPs ou ROMs."""

import csv
import itertools
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def table(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.reader(f, delimiter="\t"))


def check_log(edition, layer, beaches):
    expected = {
        "atlas": 688,
        "quinas": 14,
        "praias": 140,
        "hoenn": 21,
        "ever": 2,
        "limites": 42,
        "vistas": 1904,
        "curtos": 7,
    }
    seed = (
        HERE.parent
        / f"provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
    )
    battery = sha256(seed.read_bytes()).hexdigest()
    paths, photos, landings = {}, set(), Counter()
    with ZipFile(HERE / (edition + ".zip")) as archive:
        names = set(archive.namelist())
        assert len(names) == len(archive.infolist()), "Arquivo duplicado"
        for path in sorted(names):
            if not path.endswith(".json"):
                continue
            suite, name = path.split("/")
            record = json.loads(archive.read(path))
            moves = paths[path] = record["passos"]
            assert (
                moves[0][0] == "inicio" and len(bytes.fromhex(record["rom"])) == 32
            ), path
            if suite == "ever":
                key = {"antes.json": "parent_sha256", "depois.json": "rom_sha256"}[name]
                assert record["rom"] == layer[key], path
            else:
                assert record["rom"] == layer["rom_sha256"], path
                assert record["bateria"] == battery, path
            if suite != "praias" and path != "ever/antes.json":
                assert all(step[6] for step in moves), path
            if suite == "limites":
                assert all(s[1:7] == moves[0][1:7] for s in moves), path
            if suite in {"praias", "atlas", "hoenn"} or (
                suite == "quinas" and name != "Sea473.json"
            ):
                states = [m[1:7] for m in moves]
                assert states == states[::-1] and len(states) >= 3, path
                if suite == "praias":
                    assert [s[-1] for s in states] == [True, False, True], path
                    assert moves[-1][0].startswith("surf-"), path
                    landings[states[0][0]] += 1
                else:
                    assert all(s[-1] for s in states), path
            for move in moves:
                if move[-1]:
                    photo = f"{suite}/{move[-1]}.png"
                    # A leitura confere o CRC mesmo sem extrair a captura.
                    data = archive.read(photo)
                    assert data[:8] == b"\x89PNG\r\n\x1a\n", photo
                    assert unpack_from(">II", data, 16) == (240, 160), photo
                    photos.add(photo)
            for sav, digest in record.get("baterias", {}).items():
                assert sha256(archive.read(f"{suite}/{sav}")).hexdigest() == digest, sav
        assert {n for n in names if n.endswith(".png")} == photos
        assert len(photos) == 5119, len(photos)
        assert Counter(p.split("/")[0] for p in paths) == expected
        assert landings == beaches
    print(
        f"{edition} · {len(paths)} registros, {len(photos)} imagens e {sum(landings.values())} desembarques"
    )
    return paths


def check_index(paths):
    reference = {}
    for a, d, b, *row in table(HERE.parent / "revisao-surf-a/divisas.tsv")[1:]:
        if a.startswith(("JourneyAtlasSea", "JourneyAtlasScene")):
            key = (a.removeprefix("JourneyAtlas"), d, b.removeprefix("JourneyAtlas"))
            assert key not in reference, key
            reference[key] = row
    entries = table(HERE / "divisas.tsv")[1:]
    assert len(reference) == len(entries) == 1287
    for a, d, b, count, path, pos in entries:
        old = reference.pop((a, d, b))
        assert int(count) == int(old[2]), (a, d, b)
        if count == "0":
            assert path == f"limites/{a}-{d}-{b}.json", path
            start = paths[path][0]
            assert pos == f"{start[4]},{start[5]}", path
        else:
            moves = paths[path]
            assert any(
                (src[1], dst[0], dst[1]) == (a, d, b)
                and src[6]
                and dst[6]
                and f"{src[4]},{src[5]}→{dst[4]},{dst[5]}" == pos
                for src, dst in itertools.pairwise(moves)
            ), (a, d, b, path, pos)
    assert sum(r[3] == "0" for r in entries) == 34
    assert not reference
    print(
        f"{len(entries)} divisas por sentido, {sum(r[3] == '0' for r in entries)} sem par livre na altura 1"
    )


def main():
    if not __debug__:
        raise RuntimeError("Execute sem -O para conferir as provas.")
    layers = json.loads((ROOT / "mods/hoenn/gen1-4-coast04/manifest.json").read_bytes())
    plants = table(HERE / "plantas.tsv")
    beaches = Counter({r[0]: int(r[4]) for r in plants if int(r[4])})
    assert len(beaches) == 74
    with ZipFile(HERE / "Plantas.zip") as z:
        assert len(plants) == len(z.infolist()) == 471
        assert {r[0] + ".png" for r in plants} == set(z.namelist())
        assert z.testzip() is None
    normal = check_log("Normal", layers["Normal"], beaches)
    hard = check_log("Hard", layers["Hard"], beaches)
    assert normal == hard, "Percursos divergentes entre as edições"
    check_index(normal)
    return normal


if __name__ == "__main__":
    main()
