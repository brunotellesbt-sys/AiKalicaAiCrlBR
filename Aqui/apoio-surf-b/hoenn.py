"""Percursos complementares em Hoenn. Só o primeiro ponto de cada linha é preparado."""

from campo import DIR, REV


def trips():
    # Partir de cada lado do rochedo de Ever Grande e chegar ao mar aberto.
    for x in (17, 22):
        yield f"ever-{x}", "EverGrandeCity", x, 78, "S" * 11
    # As passarelas flutuantes aparecem pelas duas aproximações.
    yield "vila-leste", "Route131", 8, 28, "O" * 14
    yield "vila-oeste", "Route132", 68, 27, "L" * 19
    # Limite das correntes. A última casa em que ainda há controle.
    yield "corrente", "Route132", 73, 25, "O" * 5 + "S" * 2 + "L" * 5
    for x in (29, 36, 39):
        yield f"profunda-{x}", "Route127", x, 76, "S" * 7
    yield "canal-19", "Route127", 76, 45, "L" * 9 + "N" * 3 + "L"
    # Curva a leste e saída sul de Coast21.
    yield "virada", "Route128", 98, 38, "S" * 43 + "L" * 7
    yield "sul", "Sea425", 2, 26, "S" * 11
    for y in (3, 8):
        yield f"cidade-09-{y}", "MossdeepCity", 77, y, "L" * 12
    yield "cidade-10", "MossdeepCity", 78, 38, "L" * 7 + "S" * 5
    yield "norte-10", "MossdeepCity", 78, 33, "L" * 6 + "N" * 2
    for x in (44, 49):
        yield f"norte-16-{x}", "Route124", x, 3, "N" * 14
    for y in (17, 22):
        yield f"leste-17-{y}", "Route125", 76, y, "L" * 14
    for y in (48, 53):
        yield f"porto-{y}", "SlateportCity", 39, y, "L" * 12


def routes(atlas):
    inv = {v: k for k, v in atlas.g.ids.items()}
    names = {v: k for k, v in atlas.ids.items()}
    for tag, a, x, y, path in trips():
        steps = [(a, x, y, "inicio")]
        for d in path:
            _, dx, dy = DIR[d]
            g = atlas.grid(a)
            if not (0 <= y + dy < len(g) and 0 <= x + dx < len(g[0])):
                targets = []
                for c in atlas.g.map(atlas.ids[a])["connections"]:
                    if (
                        c["direction"]
                        != {"N": "up", "S": "down", "L": "right", "O": "left"}[d]
                    ):
                        continue
                    b = names[inv[c["map"]]]
                    for q, i, j in atlas.contact(a, d, b, c["offset"]):
                        if q[:2] == (x, y):
                            targets.append((b, *q[2:]))
                assert len(targets) == 1, (tag, a, x, y, d, targets)
                ((a, x, y),) = targets
            else:
                x, y = x + dx, y + dy
            steps.append((a, x, y, d))
        for i in reversed(range(len(path))):
            steps.append((*steps[i][:3], REV[path[i]]))
        yield tag, steps
