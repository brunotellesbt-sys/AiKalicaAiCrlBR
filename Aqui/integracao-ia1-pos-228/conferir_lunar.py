"""Confere os registros da revisão #230 sem depender da versão atual do Pages."""
import argparse
import gzip
import json
from pathlib import Path
from runpy import run_path
import struct

from atlas_lunar import HERE, MANIFEST, OLD, build
from partidas_ia1 import digest

legacy = run_path(str(OLD / "conferir.py"))
read = legacy["read"]

PROOF = HERE / "provas"
TEAMS = HERE.parent / "ia5-camaras-e-treino/golpes/manuais"
COAST = MANIFEST.parent.parent / "gen1-4-curvas-praia"


def publication(ed, name, record):
    base = read(PROOF / "publicacao-228.json")
    coast = read(COAST / "manifest.json")[ed]
    assert base["edicoes"][ed]["sha256_publico"] == coast["parent_sha256"]
    assert record["parent_sha256"] == coast["rom_sha256"]
    for pr, key in ((232, "parent_sha256"), (230, "rom_sha256")):
        live = read(PROOF / f"publicacao-{pr}.json")
        assert live["manifest"]["validated"]
        versions = {row["file"]: row for row in live["manifest"]["variants"]}
        row = versions[name]
        assert row["max_national"] == 493 and row["perfect_trainer_ivs"] == (ed == "Hard")
        assert len(live["downloads"]) == 3 and base["atlas"] in live["downloads"]
        assert row["sha256"] == record[key] and row["atlas"]["sha256"] == base["atlas"]["sha256"]
        assert dict(path=f"games/{name}?sha256={record[key]}", bytes=33554432,
                    sha256=record[key]) in live["downloads"]


def trainers(ed, record):
    report = read(PROOF / f"equipes-{ed}.json")
    assert report["rom"] == record["rom_sha256"]
    for suite in ("limites", "banco", "pwt"):
        path = TEAMS / f"{suite}-{ed}.json.gz"
        source = json.loads(gzip.decompress(path.read_bytes()))
        assert source["roms"] == [record["parent_sha256"], record["rom_sha256"]]
        assert source["save"] == report["save"]
        assert digest(json.dumps(source["depois"], separators=(",", ":")).encode()) == report["suites"][suite]


def atlas(report):
    assert report["registry"] == dict(chunks=533, corners=1066, habitat=[76, 18])
    expected = b"".join(struct.pack("BB", (761 + x) // 8, (241 + y) // 8)
                        for y in range(56) for x in range(53))
    assert report["gps"] == dict(points=2968, sha256=digest(expected))
    for name, pos in {"curva": [99, 35], "noroeste": [98, 31], "nordeste": [100, 31], "praia": [99, 32]}.items():
        for z in (1, 2):
            view = report["menus"][name][f"atlas-{z}x"]
            assert view["gps"] == pos and view["sand"] == 161 and view["east"] == [3, 3]
            assert view["origin"] == ([0, 0] if z == 1 else [pos[0] - 56, pos[1] - 28])


def habitat(ed, area, fauna):
    assert area["area"] == "14d89b830aff3b12924729e976114e67e828d252254c3c03cff704cef2f4f5e9"
    assert [new[0] for _, new in area["mudancas"]] == [488, 491, 492, 456, 457]
    counts = area["contagens"]
    assert len(counts) == 493 and sum(counts) == 977
    assert [i for i, n in enumerate(counts, 1) if n == 0] == [489]
    for species in (456, 457, 488, 491, 492, 489, 320, 321):
        menu = area["menus"][str(species)]
        assert menu["registros"] == sum(menu["paginas"]) == counts[species - 1]
        if species in (456, 457):
            assert menu["paginas"] == [32, 32, 32, 32, 3] and menu["passos_zoom"] == 262
    for n, case in zip((456, 457), fauna["cases"], strict=True):
        seed = f"Route106-Luffy1-{ed}-atalho.sav" if n == 456 else f"24-insignias/{ed.lower()}-24-insignias.sav"
        assert case["seed"] == digest((HERE.parent / "provas-ia2-gen1-4" / seed).read_bytes())
        assert case["badges"] == ([1, 1] if n == 456 else [8, 8])
        assert case["opponent"] == n and case["map"] == [96, 6] and case["outcome"] == 4
        assert case["initial_repel"] == 0 and case["placed"] and case["steps"][0] == [34, 42]
        assert case["flags"] == 4
        points = case["steps"]
        for i, point in enumerate(points):
            assert point == [34, 39 + abs(3 - i % 6)]
        step = -1 if (len(points) - 1) % 6 < 3 else 1
        assert case["last_input"] == ("up" if step == -1 else "down")
        # A battle on a turn can interrupt the final step.
        assert case["end"] in (points[-1], [34, points[-1][1] + step])


def verify(ed, games=None, base228=None):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    row = read(MANIFEST)[ed]
    publication(ed, name, row)
    trainers(ed, row)
    saves = legacy["check_saves"](ed, row, reports=PROOF)
    trip, sea, gps, area, fauna = [read(PROOF / f"{kind}-{ed}.json")
                                   for kind in ("viagem", "surf", "gps", "area", "fauna")]
    legacy["check_trip"](ed, row["rom_sha256"], saves, trip, sea)
    assert gps["rom"] == area["rom"] == fauna["rom"] == sea["trial"]
    teams = read(PROOF / f"equipes-{ed}.json")
    assert read(PROOF / f"equipes-lua-{ed}.json") == dict(teams, rom=sea["trial"])
    atlas(gps)
    habitat(ed, area, fauna)
    if games:
        data = (games / name).read_bytes()
        assert digest(data) == row["rom_sha256"]
        assert digest(build(data, ed)) == sea["trial"]
        if base228:
            parent = (base228 / name).read_bytes()
            coast = run_path(str(COAST / "curvas.py"))
            moves = run_path(str(MANIFEST.parent / "montar.py"))
            assert moves["install"](coast["install"](parent, ed), ed) == data
            start = moves["START"]
            code = data[start:start + row["code_size"]]
            assert coast["transform"](moves["attach"](parent, code)) == data
    print(ed, "24 retomadas, equipes, 35 migrações, GPS, AREA e encontros conferidos")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--games", type=Path)
    p.add_argument("--base228", type=Path)
    args = p.parse_args()
    if args.base228 and not args.games:
        p.error("--base228 exige --games")
    for edition in ("Normal", "Hard"):
        verify(edition, args.games, args.base228)
