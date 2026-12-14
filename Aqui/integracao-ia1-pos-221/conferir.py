"""Confere as provas preservadas sem emulador. Opcionalmente compara as ROMs da revisão."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from partidas_ia1 import HERE, LUA, PACK, ROOT, digest
from retomar_ia1 import CURRENT, POINTS, battery
from migracao import GRID_SHA, inputs

PROOF = HERE / "provas"
TORNEIO = ROOT / "Aqui/ia5-camaras-e-treino/golpes/torneio"
RIVALS = ROOT / "Aqui/ia6-kanto/golpes-rivais"
sys.path.insert(0, str(CURRENT.parent))
from iniciais import install


def read(path):
    return json.loads(path.read_bytes())


def check_saves(ed, build, *, reports=PROOF):
    after = read(reports / f"retomadas-{ed}.json")
    assert after["rom"] == build["rom_sha256"]
    history = read(PROOF / "titulos.json")[ed]
    with ZipFile(PROOF / f"{ed}.zip") as archive:
        record = json.loads(archive.read("partidas.json"))
        assert record["rom"] == read(PACK / "manifest.json")[ed]["rom_sha256"]
        assert len(archive.namelist()) == 25 and set(archive.namelist()) == {*POINTS, "partidas.json"}
        assert set(record["saves"]) == set(after["partidas"]) == set(POINTS)
        for name, expected in record["saves"].items():
            data = archive.read(name)
            report = after["partidas"][name]
            assert digest(data) == report["entrada"] == expected
            assert report["titulos"] == battery(data, name)
            assert len(bytes.fromhex(report["gravacao"])) == 32 and expected != report["gravacao"]
        for order in "AB":
            assert history[order]["origem"] == record["saves"][f"Ligas/Dois-titulos-{order}.sav"]
            assert history[order]["secoes"] == [209, 210, 211, 212]
    return record["saves"]


def private(ed, published, saves):
    trip = read(PROOF / f"viagem-{ed}.json")
    sea = read(PROOF / "sea.json")[ed]
    check_trip(ed, published, saves, trip, sea)


def check_trip(ed, published, saves, trip, sea):
    assert trip["edition"] == ed and sea["grid"] == GRID_SHA
    assert sea["parent"] == trip["base_sha256"] == published
    assert sea["trial"] == trip["private_sha256"] != published
    for x, case in zip(range(1, 7), sea["cases"], strict=True):
        assert case["x"] == x and case["origin"] == saves[f"Surf/Porto-{x}.sav"]
        assert case["beach"] != case["origin"]
    with ZipFile(LUA / "provas.zip") as proof, ZipFile(LUA / "compatibilidade.zip") as pairs:
        assert len(sea["legacy"]) == 29
        for key, raw, _, _, version in inputs(ed, proof, pairs):
            entry = sea["legacy"][key]
            assert entry["version"] == version and entry["origin"] == digest(raw) != entry["save"]
    assert trip["beach"]["connected_sand"] == 161
    assert trip["cameras"]["positions"] == 120 and len(trip["cameras"]["phases"]) == 8
    assert [item["dex"] for item in trip["legacy"]] == [488, 491, 492]
    assert [row["x"] for row in trip["old_border"]] == list(range(1, 7))
    for path, order in zip(trip["paths"], [[488, 491], [491, 488], [492]], strict=True):
        assert [row["dex"] for row in path["captures"]] == order
        assert path["outside"] == ([20, 18] if order == [492] else [34, 20])
        assert path["area"] == ([182, 72] if order == [492] else [99, 32])


def verify(ed, base, output):
    record = read(CURRENT / "manifest.json")[ed]
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    previous = read(PROOF / "publicacao-221.json")["edicoes"][ed]
    live = read(PROOF / "publicacao-226.json")["edicoes"][ed]
    assert live["sha256_base_221"] == previous["sha256_publico"]
    assert live["arquivo"] == name and live["bytes"] == 33554432
    for key in ("publico", "roms", "jogar", "baixar"):
        assert live[f"sha256_{key}"] == record["parent_sha256"]
    assert digest((CURRENT / f"{ed}.bps").read_bytes()) == record["bps_sha256"]
    if base:
        installed = install((base / name).read_bytes(), ed)
        assert installed == (output / name).read_bytes()
    with ZipFile(RIVALS / f"{ed}.zip") as archive:
        old = json.loads(gzip.decompress(archive.read("patch.json.gz")))
    new = json.loads(gzip.decompress((PROOF / "campo" / f"rivais-{ed}.gz").read_bytes()))
    assert old["rom"] == record["parent_sha256"] and new["rom"] == record["rom_sha256"]
    assert old["cases"] == new["cases"] and len(new["cases"]) == 314
    private(ed, new["rom"], check_saves(ed, record))
    print(ed, "314 equipes dos rivais, 24 retomadas públicas e 35 ensaios privados")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base226", type=Path)
    parser.add_argument("--saida", type=Path, default=ROOT / "roms")
    args = parser.parse_args()
    cmd = [sys.executable, "-BS", TORNEIO / "conferir_torneio.py", PROOF / "campo", "--rivais"]
    if args.base226:
        cmd.extend(["--roms", args.base226])
    subprocess.run(cmd, check=True)
    for edition in ("Normal", "Hard"):
        verify(edition, args.base226, args.saida)
