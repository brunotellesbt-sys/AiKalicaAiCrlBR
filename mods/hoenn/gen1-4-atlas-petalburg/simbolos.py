"""Desenho das duas escalas do Atlas nas coordenadas originais de Journey."""

from pathlib import Path
from runpy import run_path
from struct import pack_into

from atlas_journey import PAL, encode, read

HERE = Path(__file__).resolve().parent
WEST = run_path(str(HERE.parent / "gen1-4-atlas-oeste/desenho.py"))
BLACK, BROWN, LIGHT = 15, 8, 10
CITIES = WEST["settlements"]
TOWNS = WEST["TOWNS"]


def borders(rom):
    for key, x, y, w, h in CITIES(rom):
        if w < 4:
            x, w = x - 1, w + 2
        if h < 4:
            y, h = y - 1, h + 2
        yield key, x, y, w, h


def entrances(rom):
    # O fundo preto da margem direita começa na coluna 213.
    points = [
        (i % 224, i // 224)
        for i, v in enumerate(read(rom, 1))
        if v == 0 and i % 224 < 212
    ]
    if len(points) != 57:
        raise ValueError("Mudaram as entradas do Atlas")
    return points


def redraw(rom):
    mouths = entrances(rom)
    old = bytes(rom)
    for addr in PAL:
        pack_into("<H", rom, addr + 2 * BLACK, 0)
        pack_into("<H", rom, addr + 2 * BROWN, 18 | (9 << 5) | (4 << 10))
    for z in (1, 2):
        a = read(old, z)
        width = 224 * z
        # O tom mais claro de verde é usado em poucos pontos do relevo.
        # Passá-los para a cor vizinha libera uma entrada para a rocha.
        for i, col in enumerate(a):
            if col == BROWN:
                a[i] = 7

        def point(x, y, c):
            assert 0 <= x < width and 0 <= y < 112 * z
            a[y * width + x] = c

        def paint(x, y, c):
            for j in range(y * z, y * z + z):
                for i in range(x * z, x * z + z):
                    point(i, j, c)

        # O fundo reserva as colunas finais para a margem da tela.
        # Limpar as marcas antigas antes de compor as novas silhuetas.
        original = a[:]
        for p, col in enumerate(original):
            y, x = divmod(p, width)
            if col not in (0, 15) or (x >= 212 * z and col == 0):
                continue
            for delta in (2 * z, 3 * z, 4 * z):
                choices = [
                    original[p + k]
                    for k in (-delta, delta)
                    if 0 <= p + k < len(a) and original[p + k] not in (0, 9, 13, 14, 15)
                ]
                if choices:
                    a[p] = 2 if 2 in choices else choices[0]
                    break
        # As duas pontas da linha marítima encostam no bloco de Pacifidlog.
        for x in range(90, 97):
            paint(x, 98, 2)
        for x in range(96, 101):
            paint(x, 99, 2)
        # A entrada de Surf pelo norte alcança a moldura branca do porto.
        paint(18, 94, 2)
        used = {
            (x + i, y + j)
            for x, y in WEST["PORTS"]
            for i in (-1, 0, 1)
            for j in (-1, 0, 1)
        }
        paint(92, 97, 2)
        paint(98, 98, 2)
        paint(98, 97, 2)
        for key, x, y, w, h in borders(old):
            for j in range(y, y + h):
                for i in range(x, x + w):
                    assert (i, j) not in used
                    used.add((i, j))
                    edge = i in (x, x + w - 1) or j in (y, y + h - 1)
                    paint(i, j, BLACK if edge else 9 if key in TOWNS else 13)
        for x, y in mouths:
            marker(z, x, y, used, point)
        encode(rom, a, z)


def marker(z, x, y, used, point):
    # Uma borda baixa de rocha e um vão escuro. As entradas contíguas
    # usam a versão estreita para conservar a separação entre as bocas.
    small = [
        [".b.", "bbb", "bkb"],
        ["..bb..", ".blbb.", "bbbbbb", "bbkkbb", "bbkkbb", "bbkkbb"],
    ]
    large = [
        [".bbb.", "bbkbb", "bkkkb"],
        [
            "..bbbbbb..",
            ".bllbbbbb.",
            "bbbbkkbbbb",
            "bbbkkkkbbb",
            "bbkkkkkkbb",
            "bbkkkkkkbb",
        ],
    ]
    # A boca acompanha a posição do mapa. Nas ilhas mais densas a
    # abóbada pode ficar um pixel para o lado ou mais abaixo.
    offsets = [
        (0, 0),
        (0, 1),
        (0, 2),
        (-1, 0),
        (1, 0),
        (-1, 1),
        (1, 1),
        (-1, 2),
        (1, 2),
    ]
    for dx, dy, tiles in [(i, j, t) for i, j in offsets for t in (large, small)]:
        if y + dy >= 112:
            continue
        pic = tiles[z - 1]
        half = len(tiles[0][0]) // 2
        area = {
            (x + dx + i - half, y + dy + j - 2)
            for j, r in enumerate(tiles[0])
            for i, v in enumerate(r)
            if v != "."
        }
        if (
            min(i for i, j in area) >= 0
            and max(i for i, j in area) < 213
            and not used & area
        ):
            break
    else:
        raise ValueError((x, y, "sobreposição"))
    x += dx
    y += dy
    for dy, row in enumerate(pic):
        for dx, col in enumerate(row):
            if col == ".":
                continue
            px, py = (x - half) * z + dx, (y - 2) * z + dy
            # O arco em 2× tem dois pixels arredondados fora da silhueta
            # de 1×. Recortar esses cantos se já houver um símbolo ali.
            tile = (px // z, py // z)
            if tile not in used:
                point(px, py, {"b": BROWN, "l": LIGHT, "k": BLACK}[col])
                area.add(tile)
    used.update(area)
