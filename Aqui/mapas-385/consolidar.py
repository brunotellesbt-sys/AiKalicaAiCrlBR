"""Cruzar as cinco matrizes de acesso com os percursos do #385 e as duas ROMs."""

import csv
import json
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from io import StringIO
from pathlib import Path
from struct import iter_unpack, unpack_from
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AQUI = HERE.parent
sys.path[:0] = [
    str(ROOT / "tools/porymap"),
    str(ROOT / "tools/hoenn"),
    str(AQUI / "provas-gen1-4/ia4/mapas"),
]
from campanha import Campaign
from gen1_4_downloads import rom_at_layer
from legado import DEOXYS, PORTS, battery
from resumir import evidence
from test_gen1_4_estabilidade_c import PAYLOAD, POCKETS, slots

EDITIONS = ("Normal", "Hard")
LAYER = "gen1-4-duplas-galactic"
SOURCES = {
    2: "provas-ia2-gen1-4/salas-de-evento/matriz.tsv",
    3: "provas-gen1-4/ia3/lavender-v10/acessos.tsv",
    4: "provas-gen1-4/ia4/mapas/resumo.tsv",
    5: "ia5-camaras-e-treino/camaras.tsv",
    6: "ia6-kanto/interiores/matriz.tsv",
}
TECHNICAL = {
    (25, 28): "base compartilhada dos cinco concursos",
    (27, 0): "protótipo isolado da Rota 104",
    **{(24, n): "sala reservada de Ruby sem eventos locais" for n in (74, 75, 76)},
}
MOVED = {385: (24, 43), 485: (24, 14), 492: (92, 36)}


def read(path):
    with (AQUI / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def index(rows, field, expected=None):
    result = {row[field]: row for row in rows}
    assert len(result) == len(rows) and all(result), f"ID duplicado ou vazio em {field}"
    if expected is not None:
        assert set(result) == set(expected), set(result) ^ set(expected)
    return result


def tag(key):
    return "%d.%d" % tuple(key)


def parse(value):
    return tuple(map(int, value.split(".")))


def historical(cart):
    """Manter os lotes da época apenas como referências às provas originais."""
    base = index(read("redistribuicao-mapas-gen1-4.tsv"), "map_id")
    assert len(base) == 671
    keys = {v: k for k, v in cart.ids.items()}
    assert len(keys) == len(cart.ids)
    history = {}
    for lot, path in SOURCES.items():
        expected = {m for m, r in base.items() if r["responsavel_atual"] == f"IA {lot}"}
        rows = read(path)
        if lot == 4:
            indices = index(read("provas-gen1-4/ia4/mapas/indices.tsv"), "map_id", expected)
            trials = {ed: evidence(ed) for ed in EDITIONS}
        if lot == 5:
            dexes = {int(r["dex"]) for r in rows if int(r["dex"]) <= 493}
            assert len(dexes) == 35
            for ed in EDITIONS:
                doc = json.loads((AQUI / path).with_name(f"percursos-{ed}.json").read_text())
                assert doc["edicao"] == ed
                assert all(r["retorno"] for r in index(doc["casos"], "dex", dexes).values())
        for line, r in enumerate(rows, 2):
            if lot == 5:
                r["map_id"] = cart.ids[parse(r["id_sala"])]
            elif lot == 6:
                r["map_id"] = cart.ids[int(r["grupo"]), int(r["numero"])]
            m = r["map_id"]
            k = keys[m]
            if lot == 4:
                row = indices[m]
                assert k == (int(row["group"]), int(row["number"]))
                assert cart.names[k] == row["map"]
                assert all(r[ed] == trials[ed][m] == r["Normal"] for ed in EDITIONS)
                note = r["Normal"]
            else:
                assert cart.names[k] == (r["sala"] if lot == 5 else r["mapa"])
                if lot == 2:
                    note = r["corrigida"]
                    if r["prova"] not in ("rodada anterior", "estrutura"):
                        note += " · " + r["prova"]
                elif lot == 3:
                    assert k == (int(r["grupo"]), int(r["numero"]))
                    note = r["situacao"] + " · " + r["referencia"]
                elif lot == 5:
                    note = f"{r['dex']} {r['especie']} · {r['encontro']} · origem {r['id_entrada']}"
                else:
                    note = f"{r['caso']} · {r['entrada']} → {r['retorno']}"
                    if r["nota"] != "—":
                        note += " · " + r["nota"]
            assert m not in history and note.strip(), m
            history[m] = (k, lot, f"{path}#L{line}", note, r)
        index(rows, "map_id", expected)
    assert set(base) == set(history)
    return history


def network(cart):
    maps = {k: cart.map(k) for k in cart.headers}
    keys = {m: k for k, m in cart.ids.items()}
    incoming, outgoing = defaultdict(set), defaultdict(set)
    for src, info in maps.items():
        for event in info["warp_events"] + (info["connections"] or []):
            dst = keys.get(event.get("dest_map", event.get("map")))
            if dst is not None and dst != src:
                incoming[dst].add(src)
                outgoing[src].add(dst)
    return maps, incoming, outgoing


def validate_fixed(maps, ids, record):
    dst, src = tuple(record["indices"]), tuple(record["exterior"])
    assert dst != src and record["map_id"] == ids[dst]
    inside = maps[dst]["warp_events"]
    for w in maps[src]["warp_events"]:
        if w["dest_map"] != ids[dst] or [w["x"], w["y"]] != record["porta_externa"]:
            continue
        back = inside[int(w["dest_warp_id"])]
        if back["dest_map"] == ids[src] and [back["x"], back["y"]] == record["porta_interna"]:
            break
    else:
        raise AssertionError(("par de portas divergente", src, dst))
    for field, door in (("arrival", "porta_interna"), ("return", "porta_externa")):
        x, y = record[field]
        u, v = record[door]
        assert abs(x - u) + abs(y - v) <= 2, (dst, field)


def position(data):
    x, y, g, n = unpack_from("<hhBB", data, PAYLOAD)
    return [g, n, x, y]


def progress(data):
    """Comparar identidades na ordem da equipe, insígnias e conteúdo dos bolsos."""
    block = data[PAYLOAD:]
    size = block[564]
    assert 1 <= size <= 6
    party = [unpack_from("<II", block, 568 + 100 * i) for i in range(size)]
    badges = [
        bool(block[0x1E30 + n // 8] & (1 << (n % 8)))
        for base in (0x1040, 0xB5D, 0x1AB0)
        for n in range(base, base + 8)
    ]
    key = unpack_from("<H", data, 0xB4)[0]
    bags = [
        sorted(
            (item, count ^ key)
            for item, count in iter_unpack("<HH", block[start : start + 4 * length])
            if item
        )
        for start, length in POCKETS
    ]
    return party, badges, bags


def check_route104(cart, maps):
    house, street, harbor = (17, 0), (0, 19), (76, 49)
    assert cart.lids[house] == cart.lids[76, 30]
    doors = [w for w in maps[street]["warp_events"] if (w["x"], w["y"]) == (16, 50)]
    assert len(doors) == 1 and doors[0]["dest_map"] == cart.ids[harbor]
    exits = maps[house]["warp_events"]
    assert {(w["x"], w["y"]) for w in exits} == {(5, 8), (6, 8)}
    assert all(w["dest_map"] == cart.ids[street] for w in exits)


def check_old(archive, ed, k, row, incoming, outgoing):
    label = tag(k)
    path, member = battery(ed, k)
    assert (row["origem"], row["arquivo"]) == (path, member)
    with ZipFile(AQUI / path) as original:
        seed = original.read(member)
        assert row["sha256"] == sha256(seed).hexdigest()
        prior = slots(seed)[1]
        assert position(prior[1]) == row["inicio"]
    assert not incoming[k] and row["inicio"][:2] == list(k)
    if k == DEOXYS:
        assert row["saida"] == row["continua"] == [24, 4, 31, 15]
        assert outgoing[k] == {(24, 4)}
    else:
        _, outside, port = PORTS[k]
        assert outgoing[k] == {outside[:2]} and port in outgoing[outside[:2]]
        assert row["saida"] == row["retorno"] == list(outside)
        assert row["porto"] == row["continua"] == [*port, 11, 14]
        if k == (17, 0):
            assert row["rua"] == row["final"] == row["saida"]
            assert row["reentrada"] == row["porto"]
    for step, value in row.items():
        if isinstance(value, list):
            assert archive.read(f"legado/{label}-{step}.png").startswith(b"\x89PNG\r\n\x1a\n")
    for step in ["continua", "rua"] if k == (17, 0) else ["continua"]:
        data = archive.read(f"legado/{label}-{step}.sav")
        assert sha256(data).hexdigest() == row[step + "_sha256"]
        backup, active = slots(data)
        assert backup == prior and position(active[1]) == row[step]
        assert progress(prior[1]) == progress(active[1]), (ed, k, step)
        prior = active


def technical(cart, maps, k, incoming, outgoing):
    assert not incoming[k] and not outgoing[k] and not maps[k]["warp_events"]
    if k == (25, 28):

        def pointers(key):
            h = cart.headers[key]
            return cart.data[h + 4 : h + 12]

        assert all(pointers(k) == pointers((25, n)) for n in range(35, 40))
    else:
        assert not any(maps[k][f] for f in ("object_events", "coord_events", "bg_events"))
        if k == (27, 0):
            info = cart.layout(cart.lids[k])[0]
            assert (info["width"], info["height"]) == (1, 1)


def previous(ed, cart, k, lot, note, source):
    """Ler os percursos especiais, inclusive os que começam dentro do mapa."""
    m = cart.ids[k]
    if lot == 2:
        if source["prova"] == "LIGA":
            return "Liga de Hoenn", "Continue no quarto"
        if source["corrigida"] == "percurso por evento":
            return "inscrição", "recepção"
        folder = AQUI / "provas-ia2-gen1-4/acessos-dirigidos"
        with ZipFile(folder / f"{ed}.zip") as z:
            if source["corrigida"] == "percurso dirigido":
                trial = json.loads(z.read(f"corrigida/{m}.json"))
                assert trial["estado"] == "ida, Continue e volta"
                routes = json.loads((folder / "percursos.json").read_text())
                (route,) = [r for r in routes if r["map_id"] == m and r["retorno"] == trial["retorno"]]
                assert trial["grupo_numero"] == list(k) and trial["edicao"] == ed
                origin = tag(route["origem"])
                return f"{origin} · " + route["tipo"], f"{origin} {tuple(trial['retorno'])}"
            trial = json.loads(z.read(f"rodada-144/{m}.json"))
            assert trial["estado"] == "ida, volta e Continue" and trial["edicao"] == ed
            assert trial["grupo_numero"] == list(k)
            leg = trial["percurso"]
            assert leg["retorno"] == trial["depois_continue"]
            return "partida no mapa · divisa com " + tag(
                leg["destino"]
            ), f"{tag(k)} {tuple(leg['retorno'])}"
    if lot == 3:
        folder = AQUI / "provas-gen1-4/ia3/lavender-v10"
        if k == (24, 61):
            room = json.loads((folder / f"deposito-{ed}.json").read_text())
            assert room["continued_at"][:2] == list(k) and room["returned_to"] == room["locked_at"]
            return "24.57 · chave em 24.63", "24.57 após Continue"
        tide = json.loads((folder / f"mares-{ed}.json").read_text())["phases"]
        part = {(24, 50): "entrada", (24, 51): "interior"}[k]
        assert tide["alta"][part]["layout"] == cart.lids[k] and tide["alta"][part]["high"]
        assert not tide["baixa"][part]["high"] and tide["alta"]["retorno"] == tide["baixa"][
            "retorno"
        ] == [6, 3]
        return "marés · " + source["referencia"], "entrada da caverna (6, 3)"
    if lot == 4:
        folder = AQUI / "provas-gen1-4/ia4/mapas"
        if note == "passagem específica":
            rows = json.loads((folder / f"passagens-{ed}.json").read_text())["results"]
            (leg,) = [r for r in rows if r["map_id"] == m]
            a, b = tag(leg["origem"]), tag(leg["destino"])
            return f"{a} → {b}", f"{a} {tuple(leg['retorno'])}"
        prefix = {"circuito Lost Cave": "lost", "circuito Dotted Hole": "dotted"}[note]
        steps = json.loads((folder / f"{prefix}-{ed}.json").read_text())["trechos"]
        enters = {tag(r["de"]) for r in steps if r["para"] == list(k)}
        exits = {tag(r["para"]) for r in steps if r["de"] == list(k)}
        assert enters and exits
        return ", ".join(sorted(enters)), ", ".join(sorted(exits))
    assert lot == 6
    kind, name = source["caso"], cart.names[k]
    if kind != "abertura":
        with ZipFile(AQUI / f"ia6-kanto/interiores/{ed}.zip") as z:
            r = json.loads(z.read(source["pasta"] + "/resultado.json"))
        if kind == "SAVE":
            assert r["after"]["map"][0] == name
            assert r["start"][0] == source["entrada"] and r["last"][0] == source["retorno"]
        elif kind in ("sala", "quarto"):
            assert name == r["living" if kind == "sala" else "bedroom"]
            assert r["start"][0] == r["last"][0] == r["city"]
        elif kind == "reparo":
            assert r["path"]["continue"][0] == name and r["path"]["cidade"][0] == source["retorno"]
        elif kind == "Liga":
            assert r["state"]["map"][0] == name and r["after"]["map"][0] == source["retorno"]
        else:
            assert (
                kind == "evento" and r["first"][0] == name and r["after"]["map"][0] == source["retorno"]
            )
    return source["entrada"], source["retorno"]


def describe(ed, cart, maps, incoming, outgoing, history, standard, retry):
    k, lot, path, note, source = history
    mode = "percurso"
    current = standard
    proof = "porta"
    if standard["status"] == "pendente_de_percurso":
        current = retry
        proof = "dirigido"
    if current["status"] == "percurso":
        src = tuple(current["exterior"])
        access = f"{tag(src)} {cart.names[src]} {tuple(current['porta_externa'])}"
        back = f"{tag(src)} {tuple(current['return'])}"
        if proof == "dirigido":
            access += " · " + current["condicao"]
    else:
        proof = "anterior"
        access = back = ""
    if k in TECHNICAL:
        assert standard["status"] == "sem_par_reciproco"
        technical(cart, maps, k, incoming, outgoing)
        mode, proof, access, back = "técnico", "estrutura", TECHNICAL[k], "não se aplica"
    elif k in PORTS or k == DEOXYS:
        assert standard["status"] == "sem_par_reciproco"
        mode, proof = "legado", "Continue"
        if k == DEOXYS:
            access, back = "save antigo · encontro transferido para Birth Island", "24.4 RusturfTunnel"
        else:
            _, outside, port = PORTS[k]
            access = f"save antigo · fachada atual {tag(port)} {cart.names[port]}"
            back = f"{tag(outside[:2])} {cart.names[outside[:2]]} {outside[2:]}"
    elif lot == 5:
        dex = int(source["dex"])
        assert current["status"] == "percurso"
        assert tuple(current["exterior"]) == MOVED.get(dex, parse(source["id_entrada"]))
        if dex > 493:
            assert source["encontro"] == "fora da geração"
            mode = "espécie fora de Gen 1–4"
    if proof == "anterior":
        access, back = previous(ed, cart, k, lot, note, source)
    assert access and back
    return dict(
        id=tag(k),
        mapa=cart.names[k],
        layout=f"J{cart.lids[k]}",
        grupo=mode,
        lote=lot,
        registro=note,
        fonte=path,
        prova=proof,
        acesso=access,
        volta=back,
        triagem=standard["status"],
    )


def edition(ed):
    data = rom_at_layer(ROOT, ed, LAYER)
    cart = Campaign(data)
    maps, incoming, outgoing = network(cart)
    check_route104(cart, maps)
    history = historical(cart)
    result = {}
    with ZipFile(HERE / f"{ed}.zip") as archive:
        main, extra, legacy = (
            json.loads(archive.read(path))
            for path in ("portas.json", "condicoes.json", "legado/resultado.json")
        )
        digest = sha256(data).hexdigest()
        for doc in (main, extra, legacy):
            assert doc["edicao"] == ed and doc["rom"] == digest, (ed, digest)
        saves = AQUI / "provas-ia2-gen1-4"
        seed = saves / "24-insignias" / f"{ed.lower()}-24-insignias.sav"
        other = saves / f"Littleroot-{ed}.sav"
        assert main["bateria"] == extra["bateria"] == sha256(seed.read_bytes()).hexdigest()
        assert extra["littleroot"] == sha256(other.read_bytes()).hexdigest()
        checks = index(main["resultados"], "map_id", history)
        repeat = {m for m, r in checks.items() if r["status"] == "pendente_de_percurso" or "GYM" in m}
        retries = index(extra["resultados"], "map_id", repeat)
        for row in retries.values():
            assert row["partida"] in (seed.name, other.name) and row["condicao"]
        assert set(legacy["casos"]) == {tag(k) for k in [*PORTS, DEOXYS]}
        for label, row in legacy["casos"].items():
            check_old(archive, ed, parse(label), row, incoming, outgoing)
        for m, r in checks.items():
            k = history[m][0]
            info = cart.layout(cart.lids[k])[0]
            for obs in [r, retries[m]] if m in retries else [r]:
                assert tuple(obs["indices"]) == k and obs["registered_exits"] == len(
                    maps[k]["warp_events"]
                )
                assert obs["dimensions"] == [info["width"], info["height"]]
                assert obs["status"] in {"percurso", "pendente_de_percurso", "sem_par_reciproco"}
                if obs["status"] == "percurso":
                    validate_fixed(maps, cart.ids, obs)
                else:
                    assert bool(obs["tentativas"]) == (obs["status"] == "pendente_de_percurso")
            if "GYM" in m:
                assert retries[m]["status"] == "percurso", m
            result[m] = describe(ed, cart, maps, incoming, outgoing, history[m], r, retries.get(m))
    print(ed, digest[:8], Counter(row["prova"] for row in result.values()))
    return result


def render(normal, hard):
    assert set(normal) == set(hard)
    assert Counter(r["grupo"] for r in normal.values()) == {
        "percurso": 589,
        "legado": 7,
        "técnico": 5,
        "espécie fora de Gen 1–4": 70,
    }
    common = ("id", "mapa", "layout", "grupo", "lote", "registro", "fonte")
    stream = StringIO()
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    fields = ("prova", "acesso", "volta", "triagem")
    writer.writerow(["map_id", *common, *(f"{ed}_{key}" for ed in EDITIONS for key in fields)])
    for m in sorted(normal):
        a, b = normal[m], hard[m]
        assert all(a[key] == b[key] for key in common), m
        writer.writerow([m, *(a[key] for key in common), *(r[key] for r in (a, b) for key in fields)])
    return stream.getvalue().encode("utf-8")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute com as verificações ativas")
    expected = render(*(edition(ed) for ed in EDITIONS))
    output = HERE / "mapas.tsv"
    if sys.argv[1:] == ["--gravar"]:
        output.write_bytes(expected)
    elif sys.argv[1:]:
        raise SystemExit("Uso: consolidar.py [--gravar]")
    assert output.read_bytes() == expected, "Matriz divergente das provas"
    print("671 IDs conferidos nas duas edições")
