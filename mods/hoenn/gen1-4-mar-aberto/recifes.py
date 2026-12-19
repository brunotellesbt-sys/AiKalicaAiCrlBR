"""Calcular o contorno pelo terreno, sem depender de nomes ou do tamanho de uma rota."""

from collections import defaultdict
from pathlib import Path
from struct import iter_unpack, unpack, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, EVENTS, terrain

# Bancos de mar no Emerald, FireRed e na ligação das regiões.
BANKS = {
    "gTileset_P10B9050": (0x15F9, 0x1170),
    "gTileset_P10B81E0": (0x1643, 0x112B),
    "gTileset_P10B8960": (0x1643, 0x112B),
}
# Uma rocha de 2x2 é indivisível. Nunca trocar um quadrante isolado.
LARGE = {
    0: ((0x150, 0x151, 0x158, 0x159), (0x175, 0x176, 0x17D, 0x17E)),
    1: ((0x1CB, 0x1CC, 0x1D3, 0x1D4), (0x110, 0x111, 0x118, 0x119)),
}
# Laterais contínuas dos três trechos do canal norte do PR 296.
CHANNEL = {(93, 93): (14, 20, 23, 31), (94, 16): (6, 12, 0, 6), (94, 28): (8, 14, 0, 7)}

# Sete pares ao pé de uma fileira que o algoritmo conservador não
# afina sozinho. São vizinhos de uma praia, do mergulho ou de água
# com outra altura. Conferidos em campo nos dois sentidos.
LIPS = {
    (0, 21): (60, 1),
    (76, 8): (16, 43),
    (76, 9): (16, 38),
    (92, 52): (21, 23),
    (93, 21): (18, 23),
    (93, 79): (10, 8),
    (94, 55): (10, 8),
}

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def background(raw):
    # Mesma tabela do bloqueio de Emerge. Só descartar um componente
    # quando TODAS as suas casas são fundo e não há ligação com a rota.
    count, _, address = unpack_from("<III", raw, 0x1A47D8)
    if (count, address) != (5596, 0x09FF2000):
        raise ValueError("Tabela do Atlas mudou")
    out = defaultdict(set)
    for mid, y, x0, x1 in iter_unpack(
        "<HBBB", raw[address - 0x8000000 : address - 0x8000000 + 5 * count]
    ):
        out[divmod(mid, 256)].update((x, y) for x in range(x0, x1))
    return out


def links(game):
    ids = {name: k for k, name in game.ids.items()}
    sizes = {k: unpack_from("<II", game.data, game.layouts[lid]) for k, lid in game.lids.items()}
    adj = defaultdict(set)
    for key, (w, h) in sizes.items():
        for edge in game.map(key)["connections"] or []:
            other, d, off = ids[edge["map"]], edge["direction"], edge["offset"]
            if d not in ("up", "down", "left", "right"):
                continue
            ow, oh = sizes[other]
            for i in range(ow if d in ("up", "down") else oh):
                a, b = {
                    "left": ((0, i + off), (ow - 1, i)),
                    "right": ((w - 1, i + off), (0, i)),
                    "up": ((i + off, 0), (i, oh - 1)),
                    "down": ((i + off, h - 1), (i, 0)),
                }[d]
                if 0 <= a[0] < w and 0 <= a[1] < h:
                    adj[(key, a)].add((other, b))
                    adj[(other, b)].add((key, a))
    return adj


def adjacent(pt):
    x, y = pt
    return [(x + dx, y + dy) for dx, dy in DIRS]


def groups(points):
    pending = set(points)
    while pending:
        seed = pending.pop()
        stack = [seed]
        group = {seed}
        while stack:
            for q in adjacent(stack.pop()):
                if q in pending:
                    pending.remove(q)
                    group.add(q)
                    stack.append(q)
        yield group


def water(v):
    return v & 0xFC00 == 0x1000


def plans(game):
    bg = background(game.data)
    adj = links(game)
    grids = {}
    by_label = {}
    active = set()
    # Separar água navegável de fundo em ambos os lados das conexões.
    for key, lid in game.lids.items():
        bank = game.banks[lid, 0]
        if bank not in BANKS:
            continue
        w, h, data, border, fr, _ = terrain(game.data, game.layouts[lid])
        v = unpack(f"<{w*h}H", data)
        reef, sea = BANKS[bank]
        if reef not in v and not any(water(a) for a in v):
            continue
        grid = {(i % w, i // w): a for i, a in enumerate(v)}
        grids[key] = grid
        if key not in bg:
            continue
        for component in groups(pt for pt, a in grid.items() if water(a)):
            tag = (key, min(component))
            if not component <= bg[key]:
                active.add(tag)
            for pt in component:
                by_label[key, pt] = tag
    more = True
    while more:
        more = False
        for a, others in adj.items():
            tag = by_label.get(a)
            if tag is None or tag in active:
                continue
            if any(
                water(grids.get(k, {}).get(p, 0))
                and ((k, p) not in by_label or by_label[k, p] in active)
                for k, p in others
            ):
                active.add(tag)
                more = True

    def real(k, p):
        a = grids.get(k, {}).get(p, 0x400)
        return not a & 0xC00 and ((k, p) not in by_label or by_label[k, p] in active)

    for key, grid in grids.items():
        lid = game.lids[key]
        reef, sea = BANKS[game.banks[lid, 0]]
        w, h, _, border, fr, _ = terrain(game.data, game.layouts[lid])
        m = game.map(key)
        if not (reef in grid.values() or unpack_from("<H", border)[0] == reef or key[0] in (0, 37)):
            continue
        if m["map_type"] not in ("MAP_TYPE_1", "MAP_TYPE_2", "MAP_TYPE_3", "MAP_TYPE_6"):
            continue
        events = {(e["x"], e["y"]) for kind in EVENTS for e in m[kind]}
        # A curva do estaleiro separa as saídas adjacentes do PR 298.
        if key == (76, 17):
            events.update({(62, 35), (63, 35)})
        if key in CHANNEL:
            left, right, first, last = CHANNEL[key]
            events.update((x, y) for x in (left, right) for y in range(first, last + 1))

        def near(p):
            return any(real(key, q) for q in adjacent(p)) or any(
                real(k, q) for k, q in adj.get((key, p), ())
            )

        def rim(p):
            return p[0] in (0, w - 1) or p[1] in (0, h - 1)

        def plain(p):
            return grid.get(p) in (sea, 0x1273 if fr else sea) and real(key, p)

        edits = {}
        small = {p for p, a in grid.items() if a == reef}
        large = []
        for x, y in grid:
            if grid[x, y] & 1023 not in {r[0] for r in LARGE[fr]} or x + 1 >= w or y + 1 >= h:
                continue
            quad = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
            pat = tuple(grid[p] & 1023 for p in quad)
            if pat not in LARGE[fr] or any(not grid[p] & 0xC00 for p in quad):
                continue
            if events.intersection(quad):
                continue
            large.append(quad)
        # Remover os bancos interiores completos, inclusive os que formam
        # grupos. Uma margem fechada ou uma praia interrompe a remoção.
        rocks = small.union(*(set(q) for q in large))
        wet = {p for p in grid if plain(p)}
        for comp in groups(rocks):
            shell = {q for p in comp for q in adjacent(p) if q not in comp}
            if shell <= wet and not events.intersection(comp) and not any(rim(p) for p in comp):
                # Uma parede que fecha um acesso nunca vira um atalho.
                start = min(shell)
                todo = [start]
                reached = set(todo)
                while todo and not shell <= reached:
                    for q in adjacent(todo.pop()):
                        if q in wet and q not in reached:
                            reached.add(q)
                            todo.append(q)
                if shell <= reached:
                    edits.update(dict.fromkeys(comp, sea))
        # Apagar pontas internas com uma volta livre já existente. Manter
        # uma linha contínua nas divisas e no contorno da água de cenário.
        wet.update(edits)
        candidates = {p for p in small if p not in edits and p not in events and not rim(p)}
        front = set(candidates)
        while front:
            next_front = set()
            for p in sorted(front):
                if p in wet:
                    continue
                around = set(adjacent(p))
                if not (around - wet) <= small or len(around & wet) < 2:
                    continue
                x, y = p
                ring = [
                    (x + dx, y + dy)
                    for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
                ]
                flags = [q in wet for q in ring]
                if sum(a != b for a, b in zip(flags, flags[1:] + flags[:1])) > 2:
                    continue
                edits[p] = sea
                wet.add(p)
                next_front.update(candidates.intersection(ring))
            front = next_front
        # Atrás da primeira fileira: mar com a mesma colisão anterior.
        # Não abrir nem um único quadrado da borda de um mapa.
        for p in small - events - edits.keys():
            if not near(p) and not any(q in wet for q in adjacent(p)):
                edits[p] = sea | 0x400
        if key in LIPS:
            start, y = LIPS[key]
            for x in (start, start + 1):
                if (
                    (x, y) in events
                    or grid[x, y] != reef
                    or grid[x, y - 1] != reef
                    or (x, y - 1) in edits
                ):
                    raise ValueError(f"Conferir recife em {key} {(x,y)}")
                edits[x, y] = sea
        if edits:
            yield key, [
                (x, y, grid[x, y], v) for (x, y), v in sorted(edits.items(), key=lambda q: q[0][::-1])
            ]


def grade(game):
    out = ["mapa\tx\ty\tantes\tdepois"]
    for k, rows in plans(game):
        out.extend(f"{k[0]}.{k[1]}\t{x}\t{y}\t{a:04x}\t{b:04x}" for x, y, a, b in rows)
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    g = Campaign(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_text(grade(g))
