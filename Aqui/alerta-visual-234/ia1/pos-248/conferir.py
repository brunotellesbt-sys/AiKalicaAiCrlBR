"""Confere as duas etapas da v13 e o estado observado no primeiro Continue."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / "v13"), str(ROOT / "tools/unova"), str(ROOT / "tools/hoenn")]
from triagem import inspect, map_headers, pointer
from bps import apply
from water_path_saves import ARCHIVE_HASH, CASES, PROOFS, WATER, slots

GYMS = {(87, n): count for n, count in enumerate((820, 1100, 1048, 1061, 1023, 960, 1353, 977))}
SHORE = {(0, 30): 4, (37, 0): 30, (37, 56): 10}
LAND = {(15, 7), (15, 9), (18, 18), (18, 20)}


def sha(data):
    return sha256(data).hexdigest()


def layout(raw, header):
    offset = pointer(raw, header)
    w, h = struct.unpack_from("<II", raw, offset)
    start = pointer(raw, offset + 12)
    assert 0 < w * h <= (len(raw) - start) // 2
    return (w, h), memoryview(raw)[start:start + 2 * w * h]


def changes(before, after):
    old = list(map_headers(before))
    assert len(old) == 2048 and old == list(map_headers(after))
    diff = {}
    for g, n, offset in old:
        size, a = layout(before, offset)
        new_size, b = layout(after, offset)
        assert size == new_size, (g, n)
        if a != b:
            diff[g, n] = sum(x != y for x, y in zip(a.cast("H"), b.cast("H"), strict=True))
    return diff


def build(raw, name, edition):
    folder = ROOT / "mods/hoenn" / name
    row = json.loads((folder / "manifest.json").read_bytes())[edition]
    patch = (folder / f"{edition}.bps").read_bytes()
    assert sha(raw) == row["parent_sha256"] and sha(patch) == row["bps_sha256"]
    output = apply(patch, raw)
    assert sha(output) == row["rom_sha256"]
    return output


def check_batteries(z, ed, original, gyms, final):
    rom = sha(final)
    headers = {(g, n): offset for g, n, offset in map_headers(final)}

    def read(key):
        return json.loads(z.read(f"{ed}/{key}.json"))

    old = read("ginasios")
    assert len(old) == 9
    for i, row in enumerate(old):
        assert row["room"] == [87, i if i < 8 else 3]
        assert row["old_sha256"] == original and row["sha256"] == rom
        (w, h), _ = layout(final, headers[tuple(row["room"])])
        x, y = row["landing"]
        assert (x, y) == (w // 2, h - 3)
        assert row["old"] != row["landing"] and row["next"] == [x, y - 1]
        assert row["progress"]["party"]

    runs = read("legado")
    assert runs["base"] == gyms and runs["rom"] == rom
    assert len(runs["legado"]) == 12 and len(runs["perfis"]) == 8
    profiles = [r["depois"] for r in runs["perfis"].values()]
    assert {(r["protagonista"], r["imagens"][0]["surf"]) for r in profiles} == {
        (hero, surf) for hero in range(1, 5) for surf in (True, False)
    }
    for r in [*runs["legado"].values(), *profiles]:
        first = r["imagens"][0]
        xy = tuple(first["xy"])
        assert first["grupo_numero"] == [37, 56] and xy in WATER | LAND
        assert first["surf"] == (xy in WATER)
        assert r["saves"] and r["passos"][-1][-1] is False

    checks = read("retomadas")
    assert checks["rom"] == rom and len(checks["cases"]) == 18
    assert sha(PROOFS.read_bytes()) == ARCHIVE_HASH
    with ZipFile(PROOFS) as source:
        for key, (origin, point, _) in CASES.items():
            for label, position in (("continue", point), ("retorno", origin)):
                raw = source.read(f"{ed}/{key}/{label}.sav")
                slots(raw)
                record = checks["cases"][f"{key}/{label}"]
                assert record["source"] == sha(raw) and tuple(record["expected_xy"]) == position

    (width, _), grid = layout(final, headers[37, 56])
    for row in checks["cases"].values():
        xy = tuple(row["expected_xy"])
        assert xy in WATER | LAND and "failure" not in row
        for state in (row["first"], row["after"]):
            assert state["unlocked"] and state["map"] == [37, 56] and state["geometry"] == 13
            assert tuple(state["xy"]) == xy
            index = xy[1] * width + xy[0]
            assert state["word"] == struct.unpack_from("<H", grid, index * 2)[0]
            assert (state["mode"], state["height"]) == ((8, 1) if xy in WATER else (1, 3))

    control = read("controle")
    crossings = read("travessias")
    assert control["rom"] == crossings["rom"] == rom
    assert checks["cases"].keys() == control["cases"].keys() == crossings["cases"].keys()
    assert len({r["source"] for r in checks["cases"].values()}) == 18
    for key, row in checks["cases"].items():
        xy = row["expected_xy"]
        previous = control["cases"][key]
        assert previous["source"] == row["source"]
        # O controle usa a altura antiga somente nas duas margens redesenhadas.
        expected = "piso" if xy in ([15, 9], [18, 20]) else None
        assert previous.get("failure") == expected
        route = crossings["cases"][key]
        assert route["source"] == row["save"]
        track = route["track"]
        assert track[0]["xy"] == track[-1]["xy"] == xy
        assert track[0]["mode"] == track[-1]["mode"] == row["first"]["mode"]
        assert track[-1]["label"] == "regresso" and route["inputs"]
        for stop in track:
            assert 0 <= stop["inputs"] <= len(route["inputs"])
            if stop["label"] in ("bloqueio", "desembarque"):
                assert stop["mode"] == 1 and stop["xy"] in ([15, 8], [18, 19])
            elif stop["label"] == "surf":
                assert stop["mode"] == 8 and stop["xy"] in ([16, 8], [19, 19])
        assert {"bloqueio", "desembarque", "surf"} <= {stop["label"] for stop in track}

    water, shore = read("agua"), read("desembarque")
    assert water["rom"] == shore["rom"] == rom
    assert not water["reproduzir"] and not shore["reproduzir"]
    assert len(water["cenas"]) == 3 and len(shore["casos"]) == 4
    for scene in water["cenas"]:
        path = scene["percurso"]
        assert path[0] == path[-1] and all(not surf and x in (15, 18) for x, y, surf in path)
    for scene in shore["casos"]:
        path = scene["percurso"]
        x, y, surf = path[0]
        assert surf and (x, y) in WATER
        assert path[1:] == [[x - 1, y, True], [x - 2, y, False], [x - 2, y, False]]

    ports = read("portos")
    assert ports["rom"] == rom and ports["pallet"] == 248
    decks = {"JourneyPalletTownPortLodge": [18, 25], "JourneyCinnabarSailorsLodge": [8, 15],
             "JourneyRoute12SailorsLodge": None}
    assert ports["ports"].keys() == decks.keys()
    for name, deck in decks.items():
        track = ports["ports"][name]["track"]
        start = next(t for t in track if t["label"] == "saida")
        end = track[-1]
        assert end["label"] == "fim" and end["unlocked"]
        assert (end["map"], end["xy"], end["mode"]) == (start["map"], start["xy"], 1)
        if deck:
            assert {t["mode"] for t in track if t["xy"] == deck and t["map"] == start["map"]} == {1, 8}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base245", type=Path)
    parser.add_argument("--roms", type=Path, default=ROOT / "roms")
    args = parser.parse_args()
    receipt = json.loads((HERE / "publicacao-250.json").read_bytes())
    info = receipt["publicacao"]
    assert info["teste_publico"] == "success" and info["revisao_publicada"] == info["merge"]
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        original = (args.base245 / name).read_bytes()
        gyms = build(original, "gen1-4-plantas", ed)
        final = build(gyms, "gen1-4-pallet-rota115", ed)
        assert final == (args.roms / name).read_bytes()
        published = receipt["edicoes"][ed]
        assert published["arquivo"] == name
        assert (published["sha256_245"], published["sha256_247"]) == (sha(original), sha(gyms))
        assert published["atlas"]["sha256"] == receipt["atlas"]["sha256"]
        for field in ("sha256", "sha256_publico", "sha256_jogar", "sha256_baixar"):
            assert published[field] == sha(final), (ed, field)
        assert changes(original, gyms) == GYMS
        assert changes(gyms, final) == SHORE
        assert gyms[0x151292:0x151296] == final[0x151292:0x151296]
        assert gyms[0x4E7800:0x4E7A00] == final[0x4E7800:0x4E7A00]
        assert pointer(final, 0x4EE428) == 0x4F2001
        scan = inspect(final)
        assert not (scan["incompletas"] or scan["divisas"] or scan["saidas_nivel_zero"])
        with ZipFile(HERE / "registros.zip") as archive:
            assert scan == json.loads(archive.read(f"{ed}/inventario.json"))
            check_batteries(archive, ed, sha(original), sha(gyms), final)
        print(ed, sha(final), "· 8 ginásios e 3 exteriores · margens pendentes", len(scan["margens"]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O.")
    main()
