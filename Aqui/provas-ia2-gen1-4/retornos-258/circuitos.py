"""Caso 14. Conferir voltas gravadas e, separadamente, quatro desvios de terreno."""

from csv import DictReader
from functools import cache
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IA4 = ROOT / "Aqui/provas-gen1-4/ia4/desniveis"
ORIGIN = run_path(str(HERE / "origem-264/conferir.py"))
from ledges import DIR, field, map_headers, pointer

MOVES = dict(zip("LONS", DIR.values(), strict=True))
PROOF = "9a700d9a39282a8a7e602e11b168d8b60a1076ca3e06d48af3c5d94c4512f13c"


def rows(file):
    with (HERE / file).open(encoding="utf-8") as f:
        return list(DictReader(f, delimiter="\t"))


def targets(ed):
    # Somente os pares dos sete mapas com grade editada no levantamento do #267.
    report = HERE.parent / f"recuo/triagem/{ed}-depois.json"
    review = json.loads(report.read_bytes())["triagem"]
    return {
        tuple(map(int, row["id"].split("."))): review[row["id"]]["sentido_unico"]
        for row in rows("origem-264/resultado.tsv")
        if int(row["grade_alterada"])
    }


class Room:
    def __init__(self, data, header):
        self.w, self.h, self.cells, self.attrs = field(data, header)
        events = pointer(data, header + 4)

        def records(idx, size):
            if not data[events + idx]:
                return []
            start = pointer(data, events + 4 + 4 * idx)
            stop = start + size * data[events + idx]
            return [data[p:p + size] for p in range(start, stop, size)]

        self.objects = records(0, 24)
        self.warps = [unpack_from("<HHBBBB", row) for row in records(1, 8)]
        self.triggers = records(2, 16)
        self.links = []
        if unpack_from("<I", data, header + 12)[0]:
            links = pointer(data, header + 12)
            start = pointer(data, links + 4)
            for n in range(unpack_from("<I", data, links)[0]):
                self.links.append(unpack_from("<IiBB", data, start + 12 * n))

    def cell(self, x, y):
        assert 0 <= x < self.w and 0 <= y < self.h, (x, y)
        i = self.w * y + x
        return self.cells[i], self.attrs[i]

    def region(self, anchor):
        # Um patamar é a área alcançável sem saltar, com a mesma regra do #257.
        profile = ORIGIN["profile"](self.cells, self.attrs)
        floor = [-1 if k in DIR else k for k in profile]
        indices = ORIGIN["reach"](self.w, self.h, floor, anchor)
        assert min(indices) == anchor
        return {(i % self.w, i // self.w) for i in indices}


def rooms(data):
    headers = {(g, n): p for g, n, p in map_headers(data)}

    @cache
    def room(key):
        return Room(data, headers[key])

    return room


def crossings(trace, key, areas):
    """Contar mudanças entre os dois patamares na ordem real, sem fechar o fim artificialmente."""
    hits = []
    for g, n, x, y, *_ in trace:
        if (g, n) == key:
            for label, area in enumerate(areas):
                if (x, y) in area:
                    hits.append(label)
    phases = [v for v, _ in groupby(hits)]
    return tuple(sum(a == i for a in phases[:-1]) for i in (0, 1))


def archived(ed, room, original, pairs):
    path = IA4 / "provas.zip"
    assert sha256(path.read_bytes()).hexdigest() == PROOF
    with ZipFile(path) as archive:
        def read(name):
            rec = json.loads(archive.read(f"{ed}/{name}/percurso.json"))
            assert rec["edicao"] == ed and rec["rom"] == sha256(original).hexdigest()
            return rec

        meteor = read("subsolo")["circuitos"]
        granite = read("granito")["voltas"]

    # As onze descidas de Meteor Falls foram seguidas na mesma sessão.
    # Os ensaios de Granite Cave têm partidas distintas e nunca são concatenados.
    series = [[24, 1, 4, 14]]
    for circuit in meteor:
        series.extend(circuit["ida"] + circuit["volta"])
        assert series[-1][:4] == series[0]
    trips = {(24, 1): [series], (24, 7): [], (24, 9): []}
    for rec in granite.values():
        trace = [rec["origem"]] + [row[1:] for row in rec["passos"]]
        assert trace[-1] == trace[0] and trace[1] == rec["pouso"]
        trips[tuple(trace[0][:2])].append(trace)

    old = rooms(original)
    counts = {}
    for key, traces in trips.items():
        for path in traces:
            for m in {(g, n) for g, n, *_ in path}:
                assert vars(old(m)) == vars(room(m)), ("Rever percurso do #258", m)
        for a, b in pairs[key]:
            areas = room(key).region(a), room(key).region(b)
            observed = [crossings(t, key, areas) for t in traces]
            assert any(x and y for x, y in observed), (key, a, b, observed)
            counts[key, a, b] = tuple(map(sum, zip(*observed, strict=True)))
    return counts


def transition(room, source, target, direction):
    """Seguir a conexão horizontal ou as duas pontas da mesma porta."""
    key, x, y = source
    dest, u, v = target
    first, last = room(key), room(dest)
    dx, dy = MOVES[direction]
    a, b = x + dx, y + dy
    if not 0 <= a < first.w:
        assert u == (last.w - 1 if dx == -1 else 0)
        assert (3 if dx == -1 else 4, y - v, *dest) in first.links
        assert (4 if dx == -1 else 3, v - y, *key) in last.links
        assert first.cell(x, y)[0] >> 12 == last.cell(u, v)[0] >> 12
        return

    # A seta sul é acionada de cima dela. A escada é acionada ao pisar.
    if first.cell(x, y)[1] == 101 and direction == "S":
        a, b = x, y
    src, behavior = first.cell(a, b)
    assert behavior in (96, 97, 101) and not src & 0xC00
    assert behavior != 101 or (a, b) == (x, y)
    assert behavior != 96 or direction == "N"
    assert all(unpack_from("<HH", obj, 4) != (a, b) for obj in first.objects)
    assert all(unpack_from("<HH", t) != (a, b) for t in first.triggers)
    slots = [(i, w) for i, w in enumerate(first.warps) if w[:2] == (a, b)]
    (i, (_, _, level, j, n, g)), = slots
    assert (g, n) == dest and level in (0, src >> 12)
    tx, ty, level, back, n, g = last.warps[j]
    assert (g, n, back) == (*key, i)
    cell, kind = last.cell(tx, ty)
    assert level in (0, cell >> 12) and not cell & 0xC00
    assert (behavior, kind) in ((96, 101), (97, 97), (101, 96))
    assert all(unpack_from("<HH", obj, 4) != (tx, ty) for obj in last.objects)
    assert (u, v) == (tx, ty + int(kind == 96))


def check_tile(r, key, x, y, requirements):
    word, kind = r.cell(x, y)
    assert not word & 0xC00 and kind in (0, 2, 8, 12, 19, 21, 97, 101), (key, x, y)
    assert all(unpack_from("<HH", t) != (x, y) for t in r.triggers)
    for obj in r.objects:
        if unpack_from("<HH", obj, 4) == (x, y):
            # A árvore da Rota 14 continua sendo um obstáculo sem Cut.
            gfx, = unpack_from("<H", obj, 1)
            assert (key, x, y, gfx) == ((37, 32), 1, 47, 386), (key, x, y, gfx)
            requirements.add("Cut")
    assert (word >> 12 == 1) == (kind in (19, 21))
    if kind in (19, 21):
        requirements.add("Surf")
    return word >> 12, kind


def detour(room, route, pair):
    start = None
    previous = None
    steps = 0
    requirements = set()
    for row in route:
        key = int(row["grupo"]), int(row["mapa"])
        x, y = int(row["x"]), int(row["y"])
        r = room(key)
        level, kind = check_tile(r, key, x, y, requirements)
        if previous:
            source, direction = previous
            transition(room, source, (key, x, y), direction)
            steps += 1
        else:
            start = key, x, y
            assert row["direcoes"] and (x, y) in r.region(pair[0])
        for direction in row["direcoes"]:
            dx, dy = MOVES[direction]
            x, y = x + dx, y + dy
            jump = r.cell(x, y)[1]
            if steps == 0:
                assert DIR.get(jump) == (dx, dy)
                x, y = x + dx, y + dy
                assert (x, y) in r.region(pair[1])
            if kind == 101:
                assert direction != "S"  # A seta acionaria a porta.
            after, kind = check_tile(r, key, x, y, requirements)
            assert kind != 97  # Uma escada interrompe o trecho.
            assert not level or after in (0, level, 15) or {level, after} == {1, 3}
            if kind == 19:
                assert direction == "S"
            if after != 15:
                level = after
            steps += 1
        assert (x, y) == (int(row["ultimo_x"]), int(row["ultimo_y"]))
        previous = (key, x, y), row["transicao"]
    assert steps > 1 and previous == (start, "-")
    return steps - 1, sorted(requirements)


def candidates(room, pairs, segments):
    paths = {}
    route = []
    for row in segments:
        route.append(row)
        if row["transicao"] == "-":
            key = int(route[0]["grupo"]), int(route[0]["mapa"])
            (pair,) = pairs[key]
            assert (key, *pair) not in paths
            paths[key, *pair] = detour(room, route, pair)
            route = []
    assert not route
    return paths


def level_paths(data, previous, pairs):
    """Comparar o piso liberado com a grade registrada e ligar as antigas âncoras a pé."""
    plan = run_path(str(ROOT / "mods/hoenn/gen1-4-sem-ledges/oficina.py"))["plan"]()
    headers = {(g, n): h for g, n, h in map_headers(data)}
    current = rooms(data)
    for key, anchors in pairs.items():
        lid = unpack_from("<H", data, headers[key] + 18)[0]
        before, after = previous(key), current(key)
        expected = list(before.cells)
        for x, y, old, new in plan[lid]:
            i = y * before.w + x
            assert expected[i] == old, (key, x, y)
            expected[i] = new
        assert tuple(expected) == after.cells, ("Grade divergente", key)
        for field_name in ("w", "h", "objects", "warps", "triggers", "links"):
            assert getattr(before, field_name) == getattr(after, field_name), (key, field_name)
        assert not any(56 <= b <= 63 for b in after.attrs), ("Salto residual", key)
        profile = ORIGIN["profile"](after.cells, after.attrs)
        for a, b in anchors:
            for start, end in ((a, b), (b, a)):
                assert end in ORIGIN["reach"](after.w, after.h, profile, start), (key, start, end)


def verify(ed):
    restore = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py"))["rom_at_layer"]
    # As provas de salto pertencem à última etapa anterior à remoção dos ledges.
    data = restore(ROOT, ed, "gen1-4-sem-bases")
    base = restore(ROOT, ed, "gen1-4-lavender-norte")
    pairs = targets(ed)
    # Os registros de salto só descrevem a versão anterior ao nivelamento.
    room = rooms(data)
    level_paths(restore(ROOT, ed, "gen1-4-sem-ledges"), room, pairs)
    recorded = archived(ed, room, base, pairs)
    planned = candidates(room, pairs, rows("desvios.tsv"))
    assert not recorded.keys() & planned.keys()
    assert recorded.keys() | planned.keys() == {
        (key, a, b) for key, group in pairs.items() for a, b in group
    }
    return recorded, planned


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    results = verify("Normal")
    assert results == verify("Hard")
    for label, group in zip(("Gravação do #258", "Só terreno"), results):
        for (key, a, b), counts in group.items():
            print(label, "%d.%d" % key, a, b, counts)
