"""Procurar desvios dos saltos do #258 sem abrir o jogo ou escrever nos saves."""

import csv
import json
import sys
from collections import Counter, deque
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
IA4 = HERE.parents[1]
ROOT = IA4.parents[2]
IA2 = ROOT / "Aqui/provas-ia2-gen1-4"
sys.path[:0] = [
    str(ROOT / "tools/hoenn"),
    str(IA2 / "recuo"),
    str(ROOT / "Aqui/alerta-visual-234/ia1"),
]
from gen1_4_downloads import rom_at_layer
from grupos import TABLE
from ledges import DIR, field, pointer
from water_path_saves import FLAGS, PAYLOAD, slots

# Somente os andares dos seis grupos do ensaio, sem saídas para o mundo.
FLOORS = (
    [(4, 1), (4, 2), (12, 1)]
    + [(24, n) for n in range(86, 94)]
    + [(35, n) for n in (*range(103, 109), 110, 111, 112, *range(115, 121))]
)
DIRECTIONS = {"N": 58, "L": 56, "S": 59, "O": 57}
MAXIE = (24, 91), 16, 21
TALK = (24, 91), 15, 21
ICE = (35, 111)
WATER = (35, 110)


def table(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def load_floor(rom, room):
    g, n = room
    header = pointer(rom, pointer(rom, TABLE + 4 * g) + 4 * n)
    w, _, cells, attrs = field(rom, header)
    grid = {
        (i % w, i // w): (cell >> 12, attrs[i])
        for i, cell in enumerate(cells)
        if cell != 1023 and not cell & 0xC00
    }
    ledges = {(i % w, i // w): b for i, b in enumerate(attrs) if b in DIR}
    ev = pointer(rom, header + 4)
    assert not rom[ev + 2], (room, "rever eventos por coordenada")
    actors = []
    for i in range(rom[ev]):
        off = pointer(rom, ev + 4) + 24 * i
        x, y = unpack_from("<hh", rom, off + 4)
        flag = unpack_from("<H", rom, off + 20)[0]
        actors.append((x, y, rom[off], flag))
        if (room, x, y) == MAXIE:
            assert (rom[off], flag) == (6, 0x359)
            check_maxie(rom, pointer(rom, off + 16))
    if room == ICE:
        scripts = pointer(rom, header + 8)
        assert rom[scripts + 10] == 2
        trigger = pointer(rom, scripts + 11)
        assert unpack_from("<HH", rom, trigger) == (0x4001, 1)
        script = pointer(rom, trigger + 4)
        assert rom[script + 20 : script + 23] == bytes([0x3C, 35, 112])
    warps = [
        unpack_from("<hhBBBB", rom, pointer(rom, ev + 8) + 8 * i)
        for i in range(rom[ev + 1])
    ]
    return grid, ledges, actors, warps


def check_maxie(rom, script):
    # Âncoras no script do objeto 6. Uma mudança exige rever a interpretação.
    assert rom[script + 0xD4 : script + 0xD9] == bytes.fromhex("5c 34 00 59 02")
    assert rom[script + 0x11B : script + 0x12D] == bytes.fromhex(
        "53 06 00 53 02 00 53 03 00 53 04 00 53 05 00 29 59 03"
    )


def occupied(floors, flags):
    return {
        (room, x, y)
        for room, (_, _, actors, _) in floors.items()
        for x, y, _, flag in actors
        if not flag or not flags[flag // 8] & (1 << (flag % 8))
    }


def wells_for(edition):
    return json.loads(
        (IA4 / f"ginasios/revisao/{edition}/lavaridge/percurso.json").read_bytes()
    )["wells"]


def links(floors, edition):
    # Aceitar os poços com desembarque registrado. O de (5,14) é hipótese
    # separada, com o mesmo passo a leste dos outros retornos ao térreo.
    wells = wells_for(edition)
    landings = {(tuple(w["map"]), *w["well"]): tuple(w["landing"]) for w in wells}
    assert len(landings) == 8
    proofs = {}
    for row in json.loads((IA4 / f"mapas/{edition}.json").read_bytes())["results"]:
        a, b = tuple(row["indices"]), tuple(row.get("exterior", ()))
        if a in floors and b in floors:
            proofs[a, *row["porta_interna"]] = b, *row["return"]
            proofs[b, *row["porta_externa"]] = a, *row["arrival"]
    for (source, x, y), (dest, u, v) in proofs.items():
        if source[0] == 4:
            landings[dest, x, y] = u, v
    landings[(4, 1), 5, 14] = (6, 14)
    gates = {}
    for room, (grid, _, _, warps) in floors.items():
        for x, y, _, index, n, g in warps:
            dest = g, n
            if dest not in floors or (x, y) not in grid:
                continue
            u, v = floors[dest][3][index][:2]
            kind = grid[x, y][1]
            if kind in (0x29, 0x68):
                if (dest, u, v) not in landings:
                    continue
                u, v = landings[dest, u, v]
            elif kind not in (0x60, 0x61, 0x65, 0xF):
                continue  # Marcadores de pouso não ativam a passagem inversa.
            elif floors[dest][0][u, v][1] == 0x60:
                v += 1
            assert (u, v) in floors[dest][0]
            gates[room, x, y] = dest, u, v
    dotted = json.loads((IA4 / f"mapas/dotted-{edition}.json").read_bytes())["trechos"]
    assert len(dotted) == 6
    for leg in dotted:
        proofs[tuple(leg["de"]), *leg["porta"]] = tuple(leg["para"]), *leg["chegada"]
    for w in wells:
        dest = tuple(w["map"])
        proofs[(4, 3 - dest[1]), *w["well"]] = dest, *w["landing"]
    for key, expected in proofs.items():
        assert gates[key] == expected, key
    return gates


def step(floors, gates, blocked, state, direction):
    (room, x, y), cracks = state
    grid, ledges, _, _ = floors[room]
    code = DIRECTIONS[direction]
    dx, dy = DIR[code]
    u, v = x + dx, y + dy
    if ledges.get((u, v)) == code:
        u += dx
        v += dy
    if (u, v) not in grid or (room, u, v) in blocked:
        return
    height, previous = grid[x, y]
    z, kind = grid[u, v]
    if room == WATER and (kind in (16, 19) or previous in (16, 19)):
        # Surf e Waterfall são hipóteses, sem simular os diálogos.
        if 19 in (kind, previous) and dx:
            return
    elif height and z and height != z:
        return
    if kind in (0x60, 0x61, 0x65, 0xF, 0x29, 0x68):
        to = gates.get((room, u, v))
        if to is None or to in blocked:
            return
        # A seta sul exige sair do piso para baixo.
        return (to, cracks), direction + ("S" if kind == 0x65 else "")
    if room == ICE and kind == 0x26:
        bit = 1 << (20 * v + u)
        if cracks & bit:
            room = (35, 112)
            if (u, v) not in floors[room][0] or (room, u, v) in blocked:
                return
        cracks |= bit
    elif room == (35, 112) and kind == 0x20:
        while grid[u, v][1] == 0x20:
            a, b = u + dx, v + dy
            if (a, b) not in grid or (room, a, b) in blocked:
                break
            if grid[a, b][1] not in (0, 8, 0x20):
                return
            u, v = a, b
    elif kind not in (0, 8, 12) and not (room == WATER and kind in (16, 19)):
        return
    return ((room, u, v), cracks), direction


def search(floors, gates, blocked, start, target, cracks=0):
    if start in blocked or target in blocked:
        return
    initial = (start, cracks)
    queue = deque([initial])
    parent = {initial: None}
    while queue:
        current = queue.popleft()
        if current[0] == target:
            path = []
            while current != initial:
                prev, action = parent[current]
                path.append((prev[0], action, current[0]))
                current = prev
            return list(reversed(path))
        for direction in DIRECTIONS:
            move = step(floors, gates, blocked, current, direction)
            if move and move[0] not in parent:
                nxt, action = move
                parent[nxt] = current, action
                queue.append(nxt)


def coords(point):
    (g, n), x, y = point
    return f"{g}.{n}({x},{y})"


def describe(path):
    parts = []
    for _, leg in groupby(path, lambda item: item[0][0]):
        moves = list(leg)
        parts.append(coords(moves[0][0]) + " " + "".join(m[1] for m in moves))
    return " > ".join(parts)


def well_path(floors, gates, blocked, wells):
    # O registro histórico começa na porta. O desvio encontra a trilha
    # uma casa acima dela, sem sair do ginásio.
    state = (((4, 1), 13, 18), 0)
    path = []
    for w in wells:
        moves = w["controls"].translate(str.maketrans("UDLR", "NSOL"))
        if state[0] == ((4, 2), 2, 3):
            moves = "L" + moves  # passo para SAVE em flannery.py
        for key in moves:
            to, action = step(floors, gates, blocked, state, key)
            path.append((state[0], action, to[0]))
            state = to
        assert state[0] == (tuple(w["map"]), *w["landing"])
    assert path[0][2] == ((4, 1), 13, 17)
    assert path[-1][2] == ((4, 1), 13, 12)
    return path[1:]


def route(floors, gates, blocked, start, goal, trail=None):
    room, x, y = goal
    if room == (24, 86):
        assert MAXIE in blocked and (16, 22) not in floors[MAXIE[0]][0]
        assert search(floors, gates, blocked, start, goal) is None
        before = search(floors, gates, blocked, start, TALK)
        after = search(floors, gates, blocked - {MAXIE}, TALK, goal)
        assert before and after and after[0][2] == MAXIE
        return (
            "evento de Maxie",
            describe(before) + " > " + coords(TALK) + " [Maxie] > " + describe(after),
            goal,
        )

    note = {
        (4, 1): "oito poços" if y == 12 else "poço projetado",
        (12, 1): "portões móveis",
        ICE: "Surf e Waterfall" if x < 5 else "gelo fino",
        (35, 103): "escadas",
        (35, 115): "circuito arquivado",
    }[room]
    if room == (4, 1) and (x, y) in ((12, 12), (5, 14)):
        # O poço da origem expulsa o jogador uma casa para a direita.
        goal = room, x + 1, y
        note += ", patamar"
    if room == (4, 1) and y == 12:
        inbound = search(floors, gates, blocked, start, trail[0][0])
        outbound = search(floors, gates, blocked, trail[-1][2], goal)
        assert inbound and outbound is not None
        path = inbound + trail + outbound
    else:
        path = search(floors, gates, blocked, start, goal)
    assert path, (start, goal)
    changes = [(a[0], b[0]) for a, _, b in path if a[0] != b[0]]
    if room == (4, 1):
        assert len(changes) == (8 if y == 12 else 2)
    if room == ICE:
        assert (WATER in [dest for _, dest in changes]) == (x < 5)
        if any(
            a[0] == (35, 112)
            and abs(a[1] - b[1]) + abs(a[2] - b[2]) > 1
            and a[0] == b[0]
            for a, _, b in path
        ):
            note += " e deslize"
    return note, describe(path), goal


def verify_jump(tag, points, direction, floors, source):
    name, pos = tag.split("_")
    room = tuple(map(int, name.split("-")))
    x, y = map(int, pos.split("-"))
    code = DIRECTIONS[direction[0].upper()]
    dx, dy = DIR[code]
    assert floors[room][1][x, y] == code
    assert points == [x - dx, y - dy, x + dx, y + dy], tag
    area = source[name.replace("-", ".")]
    (pair,) = [(a, b) for a, b, jumps in area["saltos"] if [x, y, code] in jumps]
    if room != (12, 1):
        assert list(pair) in area["sentido_unico"]
    return (room, *points[2:]), (room, *points[:2]), f"{pair[0]}→{pair[1]}"


# Uma casa para dentro de cada porta. Em Magma, incluir os dois acessos
# da área 158, para testar também o trajeto desde a entrada externa.
PAIRS = [
    ((4, 1), 25, "L", 0, "N"),
    ((4, 1), 5, "L", 11, "S"),
    ((24, 86), 3, "S", 0, "N"),
    ((24, 86), 3, "S", 1, "N"),
    ((35, 103), 2, "S", 0, "N"),
    (ICE, 1, "S", 0, "N"),
    (ICE, 2, "O", 0, "N"),
    (ICE, 4, "O", 0, "N"),
    ((35, 115), 2, "S", 0, "N"),
]


def threshold(floors, room, area, index, side):
    grid, _, _, doors = floors[room]
    x, y = doors[index][:2]
    dx, dy = DIR[DIRECTIONS[side]]
    point = room, x + dx, y + dy
    assert point[1:] in grid
    (key,) = [int(k) for k, v in area["entradas"].items() if f"porta{index}" in v]
    return point, key


def check_pairs(floors, gates, source, blocked, edition):
    folder = IA4 / f"paginas-estojo/canal/{edition}"
    record = json.loads((folder / "registro.json").read_bytes())
    save = (folder / "canal.sav").read_bytes()
    assert sha256(save).hexdigest() == record["save"]
    later = slots(save)[1][1][PAYLOAD:]
    assert later[FLAGS][0x759 // 8] & (1 << (0x759 % 8))
    assert all(unpack_from("<H", later, 0x2198 + 2 * i)[0] == 2 for i in (0x58, 0xA0))
    post = occupied(floors, later[FLAGS])
    assert MAXIE in blocked and MAXIE not in post
    rows = []
    for room, i, d, j, e in PAIRS:
        area = source[f"{room[0]}.{room[1]}"]
        a, first = threshold(floors, room, area, i, d)
        b, last = threshold(floors, room, area, j, e)
        assert a not in blocked | post and b not in blocked | post
        assert [first, last] in area["sentido_unico"]
        out = search(floors, gates, post, a, b)
        assert out and out == search(floors, gates, blocked, a, b)
        # A ida precisa passar pelo salto sinalizado. Conservar as rachaduras
        # produzidas na ida ao calcular o retorno em Icefall.
        (jumps,) = [
            v for left, right, v in area["saltos"] if (left, right) == (first, last)
        ]
        state = a, 0
        crossed = []
        for (_, x, y), action, dest in out:
            dx, dy = DIR[DIRECTIONS[action]]
            if dest == (room, x + 2 * dx, y + 2 * dy):
                crossed.append([x + dx, y + dy, DIRECTIONS[action]])
            state, _ = step(floors, gates, post, state, action)
            assert state[0] == dest
        assert len(crossed) == 1 and crossed[0] in jumps
        back = search(floors, gates, post, b, a, state[1])
        old = search(floors, gates, blocked, b, a, state[1])
        assert back
        if room == (24, 86):
            assert old is None and search(floors, gates, post | {MAXIE}, b, a) is None
        else:
            assert old == back
        rows.append(
            {
                "mapa": f"{room[0]}.{room[1]}",
                "par_IA2": f"{first}→{last}",
                "portas": f"{i}↔{j}",
                "salto": f"{crossed[0][0]},{crossed[0][1]}",
                "ida": describe(out),
                "volta": describe(back),
                "volta_com_save_258": "mesma" if old else "requer evento",
            }
        )
    assert len({(r["mapa"], r["par_IA2"]) for r in rows}) == 8
    return rows


def audit(edition):
    old = rom_at_layer(ROOT, edition, "gen1-4-lavender-norte")
    current = (ROOT / f"roms/Pokemon-Journey-Gen1-4-{edition}.gba").read_bytes()
    seed = (IA2 / f"24-insignias/{edition.lower()}-24-insignias.sav").read_bytes()
    source = json.loads((IA2 / f"recuo/triagem/{edition}-antes.json").read_bytes())
    with ZipFile(HERE.parent / "provas.zip") as archive:
        sample = json.loads(archive.read(f"{edition}/amostra.json"))
    assert sample["rom"] == source["sha256"] == sha256(old).hexdigest()
    assert sample["semente"] == sha256(seed).hexdigest()
    floors = {m: load_floor(current, m) for m in FLOORS}
    for m in FLOORS:
        assert floors[m] == load_floor(old, m), (edition, m)
    gates = links(floors, edition)
    block = slots(seed)[1][1][PAYLOAD:]
    flags = block[FLAGS]
    assert not flags[0x759 // 8] & (1 << (0x759 % 8))  # treinador 601
    assert flags[0x1ABB // 8] & (1 << (0x1ABB % 8))  # pedras de Ruby Path
    assert all(unpack_from("<H", block, 0x2198 + 2 * i)[0] == 0 for i in (0x58, 0xA0))
    blocked = occupied(floors, flags)
    trail = well_path(floors, gates, blocked, wells_for(edition))
    report = []
    for row in table(HERE.parent / "resultados.tsv"):
        if row["situacao"] != "salto confirmado, volta pendente":
            continue
        tag = row["ponto"]
        start, goal, pair = verify_jump(
            tag, sample["saltos"][tag], row["sentido"], floors, source["triagem"]
        )
        note, legs, end = route(floors, gates, blocked, start, goal, trail)
        report.append(
            {
                "ponto": tag,
                "par_IA2": pair,
                "origem": coords(goal),
                "condição": note,
                "desvio": legs,
                "fim": coords(end),
            }
        )
    assert len({r["ponto"] for r in report}) == len(report) == 46
    index = {r["mapa"]: r for r in table(IA2 / "retornos-258/mapas.tsv")}
    counts = Counter(r["ponto"].split("_")[0].replace("-", ".") for r in report)
    for name, count in counts.items():
        if name == "12.1":
            assert name not in index and count == 15
            continue
        assert count == int(index[name]["sem_volta_comprovada"])
        pairs = {
            r["par_IA2"]
            for r in report
            if r["ponto"].startswith(name.replace(".", "-") + "_")
        }
        assert len(pairs) == int(index[name]["pares_locais"])
    controls = check_pairs(floors, gates, source["triagem"], blocked, edition)
    assert controls == table(HERE / "pares.tsv")
    print(edition, sha256(current).hexdigest(), counts)
    return report


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O")
    normal = audit("Normal")
    assert normal == audit("Hard")
    assert normal == table(HERE / "rotas.tsv")
    print(
        "46 desvios e 8 pares de áreas calculados por edição. Permanecem 120 voltas gravadas."
    )
