"""Identificação de terra firme e mar nas cenas ativas do Atlas."""
from collections import Counter
from struct import unpack
from campanha import EVENTS
from mapa import terrain

CHANNEL = {(96, 9), (96, 12)}
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
CORNERS = ((-1, -1), (1, -1), (-1, 1), (1, 1))


def scenes(game):
    ids = {v: k for k, v in game.ids.items()}
    seen = set()
    stack = [(37, 0)]
    while stack:
        k = stack.pop()
        if k not in seen:
            seen.add(k)
            stack.extend(ids[c["map"]] for c in game.map(k)["connections"] or [])
    return sorted(k for k in seen if 90 <= k[0] <= 96)


def grid(game, key):
    w, h, cells, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return {(i % w, i // w): v for i, v in enumerate(unpack(f"<{w*h}H", cells))}


def adjacent(p, dirs=DIRS):
    return [(p[0] + dx, p[1] + dy) for dx, dy in dirs]


def pieces(points):
    rest = set(points)
    while rest:
        stack = [min(rest)]
        chunk = set()
        while stack:
            p = stack.pop()
            if p in rest:
                rest.remove(p)
                chunk.add(p)
                stack.extend(adjacent(p))
        yield chunk

# O canal tem árvores de 2×3, arbustos e um contorno de relva baixa
# desenhado na areia. Desmontar o conjunto inteiro apenas nas ilhas.
DECOR = {0x3280, 0x3281, 0x041E, 0x041F, 0x0424, 0x0425, 0x0426, 0x0427, 0x0405, 0x3004,
         0x31D6, 0x31DD, 0x31DF, 0x31E6, 0x31E8, 0x31E9, 0x31EA, 0x31EB}
GRASS = 0x300D
# Acabamentos nativos de Kanto, direção vista a partir da areia.
FRINGE = {(0, -1): 0x31D6, (0, 1): 0x31E6, (-1, 0): 0x31DD, (1, 0): 0x31DF,
          (-1, -1): 0x31E8, (1, -1): 0x31E9, (-1, 1): 0x31EA, (1, 1): 0x31EB}


def grove(area, seed):
    # Propagar pela parte mais larga, sem retângulos repetidos nem
    # pontas isoladas. Deixar espaço livre nas ilhas com caverna.
    def density(p):
        return sum(n in area for n in adjacent(p, DIRS + CORNERS))

    def tie(p):
        return (p[0] * 13 + p[1] * 23 + seed * 17) % 53

    start = max(sorted(area), key=lambda p: (density(p), tie(p)))
    patch = {start}
    size = min(len(area), max(5, min(14 + seed % 9, (len(area) + 1) // 2)))
    while len(patch) < size:
        fringe = {n for p in patch for n in adjacent(p) if n in area} - patch

        def score(p):
            x, y = p[0] - start[0], p[1] - start[1]
            return (density(p) * 2 + 3 * sum(q in patch for q in adjacent(p))
                    - x*x - y*y + tie(p) // 10, tie(p))

        patch.add(max(sorted(fringe), key=score))
    return patch


def plan(game):
    changes, islands = {}, []
    for k in scenes(game):
        orig = grid(game, k)
        if not {0x112B, 0x1170}.intersection(orig.values()):
            continue
        m = game.map(k)
        blocked = {(e["x"], e["y"]) for typ in EVENTS for e in m[typ]}
        for e in m["warp_events"]:
            blocked.update(adjacent((e["x"], e["y"])))
        new = orig.copy()
        sand = 0x3115 if game.limits[game.lids[k]][0] == 640 else 0x3124
        for land in pieces(p for p, v in orig.items() if v >> 12 != 1):
            if (len(land) < 9 or any(n not in orig for p in land for n in adjacent(p))
                    or any(orig[p] == GRASS for p in land)):
                continue
            ornament = {p for p in land if k in CHANNEL and orig[p] in DECOR}
            sandbed = {p for p in land if orig[p] == sand} | ornament
            # A espuma, curvas, fachadas, pedras e toda célula tocando
            # água (inclusive na diagonal) ficam fora da contagem.
            inside = {p for p in sandbed - blocked
                      if all(n in land for n in adjacent(p, DIRS + CORNERS))}
            areas = sorted(pieces(inside), key=len, reverse=True)
            if not areas or len(areas[0]) <= 4:
                continue
            area = areas[0]
            patch = grove(area, sum(k) + sum(min(land)))
            for p in ornament:
                new[p] = sand
            for p in patch:
                new[p] = GRASS
            if sand == 0x3115:
                for p in sandbed - patch - blocked:
                    for d in DIRS + CORNERS:
                        if (p[0] + d[0], p[1] + d[1]) in patch:
                            new[p] = FRINGE[d]
                            break
            islands.append((k, min(land), len(area), sorted(patch)))
        rows = [(x, y, v, new[x, y]) for (x, y), v in orig.items() if new[x, y] != v]
        if rows:
            changes[k] = rows
    if Counter(k for k, *_ in islands if k in CHANNEL) != {(96, 9): 3, (96, 12): 4}:
        raise ValueError("Ilhas do canal")
    return changes, islands
