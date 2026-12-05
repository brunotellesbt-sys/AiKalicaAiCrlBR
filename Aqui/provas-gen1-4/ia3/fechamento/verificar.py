"""Recalcula a cobertura, as fases visuais e os percursos das duas edições."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def read(file):
    return json.loads(gzip.decompress((HERE / file).read_bytes()))


def verify_edges(name, edition, records):
    failed, maps, pairs = set(), set(), set()
    with ZipFile(HERE / f"recortes-{name}.zip") as archive:
        samples = {item.stem: archive.read(item.name) for item in map(Path, archive.namelist())}
    assert all(len(data) == 512 and hashlib.sha256(data).hexdigest() == key
               for key, data in samples.items())
    for record in records:
        m, n = record["m"], record["b"]
        pair = tuple(sorted((m, n)))
        assert pair not in pairs and m != n
        pairs.add(pair)
        maps.update(pair)
        start, away, back = record["stages"]
        stages = [start, away, back]
        assert [s["map"] for s in stages] == [m, n, m]
        assert [s["xy"] for s in stages] == [record["a"], record["e"], record["a"]]
        assert start["rect"] == back["rect"] and all(s["rect"][2] == 16 and s["ff"] for s in stages)
        assert start["frame"] < away["frame"] < back["frame"]
        dx, dy = record["d"]
        assert abs(dx) + abs(dy) == 1
        assert [start["rect"][i] - away["rect"][i] for i in (0, 1)] == [16 * dx, 16 * dy]
        for s in stages:
            assert s["captura_rgb565"] in s["pixels"] and s["captura_rgb565"] in samples
        common = set.intersection(*(set(s["pixels"]) for s in stages))
        assert common == set(record["common"])
        if not common:
            failed.add(pair)
    print(edition, name, len(pairs), "divisas,", len(failed), "amostras divergentes")
    return pairs, maps, failed


def verify_trips(r):
    assert len(r["balsas"]) == 21 and len({t["case"] for t in r["balsas"]}) == 21
    for t in r["balsas"] + r["rotas"] + r["bilhetes"] + r["resgate"] + r["continues"]:
        assert t["controls"] and all(p["ff"] for p in t["points"])
    for t in r["balsas"]:
        first, last = t["points"][0], t["points"][-1]
        assert (first["map"], first["xy"]) == (last["map"], last["xy"])
        assert any(p["stage"] == "ida-chegada" and p["map"] != first["map"] for p in t["points"])
    assert len(r["rotas"]) == 32 and len({t["case"] for t in r["rotas"]}) == 32
    for t in r["rotas"]:
        a, b, *tail = t["points"]
        if t["kind"] == "corrente livre":
            assert b["xy"] != tail[0]["xy"]
        else:
            assert a["map"] != b["map"] and a["map"] == tail[-1]["map"]
            if t["kind"] in ("Dive e retorno", "divisa em Surf") or t["case"].endswith("-Marine"):
                assert a["xy"] == tail[-1]["xy"]
    rescue = r["resgate"][0]["points"]
    assert rescue[0]["map"] == rescue[-1]["map"] == "JourneySootopolisHarbor"
    assert rescue[-1]["xy"] == [8, 12] and all(p["map"] == "JourneySootopolisRescue" for p in rescue[1:-1])
    assert {t["case"] for t in r["bilhetes"] if t["kind"] == "embarque recusado"} == {"kanto", "sem-ticket", "sem-scott"}
    assert len(r["bilhetes"]) == 7
    assert len({t["m"] for t in r["choques"]}) == 534
    for t in r["choques"]:
        assert t["ff"] and t["retorno"] == [t["m"], *t["xy"]] and t["livre"] != t["xy"]
        assert t["word"] & 0xc00 and t["word"] & 1023 in (0x243, 0x1f9)
        assert [v + k for v, k in zip(t["xy"], t["direcao"])] == t["obstaculo"]
    assert len({t["m"] for t in r["bloqueados"]}) == 74
    for t in r["bloqueados"]:
        assert t["ff"] and t["livres_ram"] == t["livres_rom"] == 0
        assert t["posicoes"] == [[t["m"], *t["pos"]]] * 4
    assert len(r["cascos"]) == 5 and len(r["memoria"]) == 13
    for t in r["cascos"]:
        assert len(t["points"]) == 3 and all(len(p["atores"]) == 1 for p in t["points"])
        assert t["points"][0]["map"] == t["points"][2]["map"] != t["points"][1]["map"]
    for t in r["memoria"]:
        points = t["points"]
        assert all(p["ff"] for p in points) and t["controls"]
        if t["kind"] == "portal e retorno ao mar":
            assert len(points) == 5 and points[0]["map"] == points[4]["map"]
            assert points[1]["map"] == points[3]["map"] != points[2]["map"]
        elif t["kind"].startswith("pousada"):
            assert points[0]["map"] == t["case"]
            assert points[1]["map"] == points[3]["map"] != points[2]["map"]
    assert len(r["continues"]) == 2
    for t in r["continues"]:
        first, cold, neighbor, back = t["points"]
        assert first["map"] == cold["map"] == back["map"] != neighbor["map"]
        assert first["xy"] == cold["xy"] == back["xy"] and t["contador"][1] == t["contador"][0] + 1


def verify_trainers():
    from PIL import Image

    with ZipFile(HERE / "treinadores-154.zip") as archive:
        for ed, rows in read("treinadores-154.json.gz").items():
            assert len(rows) == len({r["flag"] for r in rows}) == len({r["treinador"] for r in rows}) == 96
            for r in rows:
                assert r["id_adversario_em_0x0200081a"] == r["treinador"]
                assert not r["flag_antes"] and r["flag_apos_luta"] and r["flag_no_save"]
                assert r["flag_apos_continue"] and r["outras_95_flags_apagadas"] and r["texto_no_save"] == "FAST"
                assert r["contador_save_depois"] == r["contador_save_antes"] + 1
                prefix = f'{ed}/{r["treinador"]}/'
                assert hashlib.sha256(archive.read(prefix + "vitoria.sav")).hexdigest() == r["bateria_salva_sha256"]
                captures = {"luta-54.png": r["imagens"]["luta"]["54"], "continue.png": r["imagens"]["cold_continue"]}
                for filename, record in captures.items():
                    with archive.open(prefix + filename) as file, Image.open(file) as img:
                        assert hashlib.sha256(img.convert("RGB").tobytes()).hexdigest() == record["pixels_sha256"]


def verify_recent(failed):
    from PIL import Image

    def check_picture(bundle, path, row):
        with bundle.open(path) as file, Image.open(file) as img:
            assert hashlib.sha256(img.convert("RGB").tobytes()).hexdigest() == row["pixels"]
        assert row["ff"]

    for name in ("156-corrigida", "158-corrigida"):
        cases = read(f"percursos-{name}.json.gz")
        pairs = {}
        for ed, rows in read(f"divisas-{name}.json.gz").items():
            pairs[ed], _, problems = verify_edges(name, ed, rows)
            assert not problems and len(pairs[ed]) == 48 and failed <= pairs[ed]
            r = cases[ed]
            assert len(r["cascos"]) == 5 and len(r["bilhetes"]) == 7
            for boat in r["cascos"]:
                assert len(boat["points"]) == 3 and boat["controls"]
                assert all(len(p["atores"]) == 1 and p["ff"] for p in boat["points"])
            assert {t["case"] for t in r["bilhetes"] if t["kind"] == "embarque recusado"} == {"kanto", "sem-ticket", "sem-scott"}
            if name == "158-corrigida":
                with ZipFile(HERE / "atlas-v10-capturas.zip") as bundle:
                    assert len(r["barreiras"]) == 9
                    for key, row in r["barreiras"].items():
                        assert row["frames"] == 90 and row["word"] & 0xc00
                        check_picture(bundle, f"{ed}/rotas/{key}.png", row)
                    assert {k: len(v["points"]) for k, v in r["desvios"].items()} == {"A_TRIP": 9, "B_TRIP": 5, "TRIP": 7}
                    for trip in r["desvios"].values():
                        places = [(p["map"], p["xy"]) for p in trip["points"]]
                        assert places == places[::-1] and trip["controls"]
                        for p in trip["points"]:
                            check_picture(bundle, f'{ed}/rotas/{p["stage"]}.png', p)
                    landing = r["desvios"]["A_TRIP"]["points"][4]
                    assert (landing["map"], landing["xy"]) == ("JourneyAtlasScene015", [20, 30])
                    assert {save["lane"] for save in r["saves"]} == {"A", "B", "E"}
                    for save in r["saves"]:
                        first, second = save["boots"]
                        assert second["counter"] == first["counter"] + 1
                        for boot in save["boots"]:
                            assert [boot["map"], *boot["xy"]] == save["destination"] and boot["geometry_version"] == 10
                            check_picture(bundle, f'{ed}/saves/{save["lane"]}/{boot["stage"]}.png', boot)
        assert pairs["Normal"] == pairs["Hard"]


def main():
    families = ["147-antes", "147-corrigida", "151-corrigida", "154-corrigida"]
    results = {}
    for name in families:
        data = read(f"divisas-{name}.json.gz")
        results[name] = {ed: verify_edges(name, ed, tests) for ed, tests in data.items()}
        assert results[name]["Hard"] == results[name]["Normal"]
        if name.endswith("corrigida"):
            trips = read(f"percursos-{name}.json.gz")
            for cases in trips.values():
                if name.startswith("151-"):
                    assert {t["case"] for t in cases["balsas"]} == {"balsa-10", "balsa-15"}
                else:
                    verify_trips(cases)
    all_pairs, _, failed = results["147-antes"]["Normal"]
    assert len(all_pairs) == 709 and len(failed) == 29
    for name in families[1:]:
        pairs, _, problems = results[name]["Normal"]
        assert not problems and pairs == (failed if name.startswith("151") else all_pairs)
    verify_trainers()
    verify_recent(failed)
    with (HERE / "fila.tsv").open() as source:
        ledger = list(csv.DictReader(source, delimiter="\t"))
    assert len(ledger) == len({r["map_id"] for r in ledger}) == 944
    counts = {s: sum(r["resultado"] == s for r in ledger) for s in {r["resultado"] for r in ledger}}
    assert counts == {"percurso anterior": 192, "percurso novo": 404, "sem casa livre": 74,
                      "retirado do Atlas": 273, "protótipo": 1}
    for name in ("147-corrigida", "154-corrigida"):
        for ed, cases in read(f"percursos-{name}.json.gz").items():
            covered = set(results[name][ed][1])
            for category in ("balsas", "rotas", "resgate", "memoria"):
                covered.update(p["map"] for t in cases[category] for p in t["points"])
            expected = {r["mapa"] for r in ledger if r["resultado"].startswith("percurso")}
            assert len(expected) == 596 and expected <= covered
    print("Fila conferida.", counts)


if __name__ == "__main__":
    main()
