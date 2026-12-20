"""Acabamento local da Rota 97 e fechamento junto aos faróis de Vermilion."""

from struct import unpack

CYCLING, CITY = (96, 12), (37, 5)
WATER, OUTSIDE, REEF = 0x112B, 0x152B, 0x1643


def route(g):
    # A interpolação da costa avançava até duas colunas em uma linha.
    # Contornar cada degrau por fora da faixa de Surf já navegável.
    bounds = []
    for row in g[:74]:
        left, right = [x for x, v in enumerate(row) if v == REEF]
        bounds.append((left, right))
    for y, ((l, r), (a, b)) in enumerate(zip(bounds, bounds[1:])):
        for start, end, j in (
            (min(l, a), max(l, a), y if l > a else y + 1),
            (min(r, b), max(r, b), y if r < b else y + 1),
        ):
            for x in range(start, end + 1):
                if g[j][x] not in (OUTSIDE, REEF):
                    raise ValueError(("Limite fora do recife", x, j))
                g[j][x] = REEF

    # O carimbo de grama de 2x2 deixava um ponto verde no meio da praia.
    for y, old in ((58, [0x31EB, 0x31EA]), (59, [0x31E9, 0x31E8])):
        if g[y][26:28] != old:
            raise ValueError("Areia diferente da foto")
        g[y][26:28] = [0x3115] * 2

    # Pontas de árvore contra água e não contra um retângulo de grama.
    # A mata da Rota 18 continua com a mesma fase na costura ao sul.
    for x in range(0, 28, 2):
        if 18 <= x < 26:
            continue
        top = 72 if 8 <= x <= 12 else 76 if x == 16 else 74
        g[top][x : x + 2] = [0x50A, 0x50B]
        if top == 72:
            g[73][x : x + 2] = [0x414, 0x415]
            g[74][x : x + 2] = [0x41C, 0x41D]
    for x, y in ((14, 72), (16, 74), (28, 73)):
        g[y][x : x + 2] = [0x5CB, 0x5CC]
        g[y + 1][x : x + 2] = [0x5D3, 0x5D4]
    for y in (74, 75, 76):
        g[y][18] = WATER
    g[74][25] = WATER
    # Completar a copa sobre a primeira fileira de troncos do mapa vizinho.
    for j, pair in enumerate(
        ((0x50A, 0x50B), (0x414, 0x415), (0x41C, 0x41D), (0x414, 0x415)), 76
    ):
        if g[j][28:30] != [OUTSIDE, OUTSIDE]:
            raise ValueError("Margem da Rota 18 diferente")
        g[j][28:30] = pair


def city(g):
    # O primeiro bloco sólido dos dois faróis fica na linha 33.
    # A fileira antiga em y=39 deve desaparecer também fora da tela do cais.
    for y in range(33, 40):
        for x in range(48):
            if y == 33:
                if x < 20 or x > 26:
                    g[y][x] = REEF
            elif 20 <= x <= 26 and y <= 37:
                if y >= 35 and not (22 <= x <= 24):
                    g[y][x] |= 0x400
            else:
                g[y][x] = OUTSIDE


def plan(game):
    result = {}
    for key, lid, w, h, draw in [
        (CITY, 486, 48, 40, city),
        (CYCLING, 1837, 76, 80, route),
    ]:
        if game.lids[key] != lid:
            raise ValueError(key)
        desc, grid, _, _ = game.layout(lid)
        if (desc["width"], desc["height"]) != (w, h):
            raise ValueError(desc)
        raw = unpack(f"<{w * h}H", grid)
        g = [list(raw[i : i + w]) for i in range(0, w * h, w)]
        draw(g)
        result[key] = [
            (i % w, i // w, a, g[i // w][i % w])
            for i, a in enumerate(raw)
            if a != g[i // w][i % w]
        ]
    return result
