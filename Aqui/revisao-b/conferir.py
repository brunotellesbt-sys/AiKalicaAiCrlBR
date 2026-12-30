"""Cruzar as duas ROMs, as provas do #345 e os pares históricos do caso 14."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IA2 = ROOT / "Aqui/provas-ia2-gen1-4"
IA4 = ROOT / "Aqui/provas-gen1-4/ia4/desniveis/retornos"
sys.path.insert(0, str(ROOT / "tools/hoenn"))
import test_gen1_4_ginasios as gym
from gen1_4_downloads import rom_at_layer

C = run_path(str(IA2 / "retornos-258/circuitos.py"))
WALK = run_path(str(HERE / "percorrer.py"))


def gyms(ed, game):
    archive = gym.Campaign(rom_at_layer(ROOT, ed, gym.LAYER.name))
    code = (gym.LAYER.parent / "gen1-4-plantas/continue.hex").read_text()
    section = slice(0x4E7800, 0x4E7800 + len(bytes.fromhex(code)) + 8 * 8)
    assert game.data[section] == archive.data[section]
    with ZipFile(gym.LAYER / "provas" / f"{ed}.zip") as z:
        digest = sha256(archive.data).hexdigest()
        for i, (_, width, height, *_) in enumerate(gym.SPECS):
            key = (87, i)
            lid = game.lids[key]
            assert lid == archive.lids[key]
            assert game.layout(lid) == archive.layout(lid)
            assert game.map(key) == archive.map(key)
            for bank in (0, 1):
                assert game.resources[game.banks[lid, bank][9:]] == archive.resources[
                    archive.banks[lid, bank][9:]]
            gym.GinasiosExtras().conferir_sala(game, i, width, height)
            record = json.loads(z.read(f"depois/{i}.json"))
            assert record["sha256"] == digest
            assert tuple(record["continua"]) in gym.geometry(i)[1]
            for name in ("entrada", "lider", "continue", "saida", *(f"posto{k}" for k in range(4))):
                assert z.read(f"depois/{i}-{name}.png").startswith(b"\x89PNG")


def coord(pt):
    return ",".join(map(str, pt))


def returns(ed, game, previous):
    review = json.loads((IA2 / f"recuo/triagem/{ed}-depois.json").read_bytes())["triagem"]
    pairs = {(tuple(map(int, k.split("."))), tuple(p))
             for k, report in review.items() for p in report["sentido_unico"]}
    assert len(pairs) == 42 and len({k for k, _ in pairs}) == 22
    for key, (a, b) in pairs:
        room = C["Room"](game.data, game.headers[key])
        terrain = C["ORIGIN"]["profile"](room.cells, room.attrs)
        assert not any(56 <= attr <= 63 for attr in room.attrs)
        for start, end in ((a, b), (b, a)):
            assert end in C["ORIGIN"]["reach"](room.w, room.h, terrain, start)
    with ZipFile(HERE / f"{ed}.zip") as z:
        assert z.testzip() is None
        log = json.loads(z.read("resultado.json"))
        assert log["rom"] == sha256(game.data).hexdigest() and log["edicao"] == ed
        source = IA2 / f"24-insignias/{ed.lower()}-24-insignias.sav"
        assert log["bateria"] == sha256(source.read_bytes()).hexdigest()
        assert len(log["testes"]) == len(pairs) + len(list(WALK["positions"]()))
        assert len(WALK["TESTS"]) == len(pairs)
        tracks, rows = [], []
        for name, key, start, route, pair in WALK["TESTS"]:
            pairs.remove((key, pair))
            info = log["testes"][name]
            assert tuple(info["mapa"]) == key and tuple(info["par"]) == pair
            assert info["ida"] == route
            points = [start]
            for letter in route:
                dx, dy = C["MOVES"][letter]
                x, y = points[-1]
                points.append((x+dx, y+dy))
            historical = C["Room"](previous.data, previous.headers[key])
            assert start in historical.region(pair[0])
            assert points[-1] in historical.region(pair[1])
            assert tuple(info["continue"]) == points[-1]
            assert list(map(tuple, info["passos"])) == points + points[-2::-1]
            assert sha256(z.read(f"{name}.sav")).hexdigest() == info["save"]
            for stage in ("inicio", "outro-lado", "continue", "volta"):
                assert z.read(f"{name}-{stage}.png").startswith(b"\x89PNG")
            tracks.append((key, points))
            rows.append((name, "%d.%d" % key, game.names[key], *pair, coord(start),
                         coord(points[-1]), coord(start), route))
        for name, key, start, route, _ in WALK["positions"]():
            info = log["testes"][name]
            assert info["ida"] == route and tuple(info["mapa"]) == key
            assert tuple(info["passos"][0]) == start
            for stage in ("inicio", "outro-lado", "volta"):
                assert z.read(f"{name}-{stage}.png").startswith(b"\x89PNG")
        assert not pairs
    return rows, tracks, log["testes"]


def other_floors(game, tracks, records):
    # Os 46 desvios do #274 não são 46 pares. O mesmo patamar pode ter
    # muitos pontos de salto. Conferir cada origem e pouso separadamente.
    rows = []
    with (IA4 / "rotas.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            g, n, x, y = map(int, re.findall(r"\d+", row["origem"]))
            key = (g, n)
            a, b, cx, cy = map(int, re.findall(r"\d+", row["ponto"]))
            assert (a, b) == key and abs(cx-x) + abs(cy-y) == 1
            segment = [(x, y), (cx, cy), (2*cx-x, 2*cy-y)]
            room = C["Room"](game.data, game.headers[key])
            terrain = C["ORIGIN"]["profile"](room.cells, room.attrs)
            u, v, w = (terrain[y*room.w+x] for x, y in segment)
            assert all(0 <= t <= 15 for t in (u, v, w))
            assert all(l == r or l in (0, 15) or r in (0, 15) for l, r in ((u, v), (v, w)))
            played = any(k == key and p[i:i+3] in (segment, segment[::-1])
                         for k, p in tracks for i in range(len(p)-2))
            if not played:
                info = records[row["ponto"]]
                assert tuple(info["mapa"]) == key and info["par"] is None
                assert list(map(tuple, info["passos"])) == segment + segment[-2::-1]
            rows.append((row["ponto"], game.names[key], *(coord(p) for p in segment),
                         "percurso do par" if played else "travessia local"))
    assert len(rows) == len({r[0] for r in rows}) == 46
    return rows


def verify(ed):
    game = gym.Campaign((ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes())
    gyms(ed, game)
    previous = gym.Campaign(rom_at_layer(ROOT, ed, "gen1-4-sem-bases"))
    rows, tracks, records = returns(ed, game, previous)
    positions = other_floors(game, tracks, records)
    print(ed, "8 salas,", len(rows), "pares,", sum(len(row[-1])*2 for row in rows),
          "passos,", Counter(r[-1] for r in positions))
    return rows, positions


def report(name, title, rows):
    text = "".join("\t".join(map(str, r)) + "\n" for r in [title, *rows])
    path = HERE / name
    if "--gerar" in sys.argv:
        path.write_text(text, encoding="utf-8")
    assert path.read_text(encoding="utf-8") == text


if __name__ == "__main__":
    gym.GinasiosExtras().test_plantas_distintas()
    gym.GinasiosExtras().test_partidas()
    rows, positions = verify("Normal")
    hard = verify("Hard")
    assert hard == (rows, positions)
    report("pares.tsv", ("prova", "mapa", "nome", "A", "B", "início", "Continue", "volta", "ida"), rows)
    report("posicoes.tsv", ("salto_antigo", "nome", "origem", "meio", "destino", "prova"), positions)
