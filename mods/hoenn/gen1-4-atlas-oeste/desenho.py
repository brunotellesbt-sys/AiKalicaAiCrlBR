"""Traços em coordenadas do Atlas 224 × 112, com a mesma geometria no zoom."""

from struct import pack_into, unpack_from
from build_gen1_4_good_rod import map_header, pointer
from atlas_journey import PAL, read, encode

# Números das sedes no cabeçalho da campanha. O grupo 37 inclui as Sete Ilhas.
SETTLEMENTS = {(0, n) for n in range(16)} | {(37, n) for n in range(19) if n != 11}
TOWNS = {(0, n) for n in range(9, 16)} | {(37, 0), (37, 4)}
PORTS = [(96, 40), (87, 6), (18, 96)]

# Nas ilhas, respeitar os limites da terra e da estrada. Nos demais locais
# estreitos, deixar folga para o desenho da caverna, inclusive em 2x.
# Cada entrada contém esquerda, topo, largura e altura.
LIMITS = {
    (37, 6): (60, 25, 7, 4), (37, 5): (74, 37, 5, 5),
    (0, 0): (22, 93, 5, 4),
    (0, 1): (53, 97, 4, 6),
    (0, 2): (57, 84, 4, 3),
    (0, 4): (70, 66, 4, 3),
    (0, 5): (97, 75, 8, 4),
    (0, 6): (125, 81, 5, 3),
    (0, 7): (111, 88, 3, 3),
    (0, 8): (137, 91, 3, 2),
    (0, 11): (27, 109, 3, 2),
    (0, 15): (94, 96, 3, 2),
    (37, 8): (31, 58, 3, 3),
    (37, 12): (134, 38, 3, 2),
    (37, 13): (166, 40, 3, 3),
    (37, 14): (201, 48, 3, 2),
    (37, 15): (155, 66, 2, 2),
    (37, 16): (192, 78, 3, 2),
    (37, 17): (161, 101, 3, 2),
    (37, 18): (195, 96, 3, 2),
}


def relocate(rom):
    start = pointer(rom, 0x17AA0C)
    for i in range(1223):
        p = start + i * 12
        k = divmod(unpack_from("<H", rom, p)[0], 256)
        if k in LIMITS:
            x, y, w, h = LIMITS[k]
            pack_into("<BB", rom, p + 4, x + w // 2, y + h // 2)


def caves(pixels, scale):
    # A boca escura e as pedras contíguas pertencem à arte original.
    span = 224 * scale
    for i, v in enumerate(pixels):
        if i % span >= 212 * scale or v != 0:
            continue
        yield i
        for dy in range(-scale, scale + 1):
            for dx in range(-scale, scale + 1):
                k = i + dy * span + dx
                if 0 <= k < len(pixels) and pixels[k] == 15:
                    yield k


def settlements(rom):
    # Tamanho por eixo, com centro ímpar para a mira e piso de 5 pixels.
    def radius(n):
        return 4 if n >= 80 else 3 if n >= 48 else 2

    start = pointer(rom, 0x17AA0C)
    found = set()
    for i in range(1223):
        m, x, y = unpack_from("<HxxBB", rom, start + 12 * i)
        key = divmod(m, 256)
        if key not in SETTLEMENTS:
            continue
        assert key not in found and i < 83
        found.add(key)
        w, h = unpack_from("<II", rom, pointer(rom, map_header(rom, m)))
        rx, ry = radius(w), radius(h)
        box = LIMITS.get(key, (x - rx, y - ry, 2 * rx + 1, 2 * ry + 1))
        assert (x, y) == (box[0] + box[2] // 2, box[1] + box[3] // 2)
        yield key, *box
    assert found == SETTLEMENTS


def symbols(rom, a, scale, paint):
    stride = 224 * scale
    # O porto de Lavender é a matriz original. Copiar também os subpixels do zoom.
    for cx, cy in PORTS[1:]:
        for j in range(-scale, 2 * scale):
            p = (cy * scale + j) * stride + (cx - 1) * scale
            q = (40 * scale + j) * stride + 95 * scale
            a[p : p + 3 * scale] = a[q : q + 3 * scale]
    for x, y, w, h, c in [
        (74, 67, 1, 2, 10),
        (191, 78, 1, 2, 11),
        (21, 94, 1, 2, 11),
        (109, 87, 6, 5, 4),
        (92, 96, 6, 4, 1),
        (132, 37, 5, 4, 3),
        (165, 39, 5, 4, 3),
        (200, 47, 5, 4, 10),
        (155, 66, 5, 3, 3),
        (192, 78, 5, 3, 11),
        (161, 101, 5, 2, 11),
        (194, 96, 5, 2, 10),
        (30, 57, 6, 5, 3),
        (52, 96, 5, 7, 11),
        (53, 103, 4, 1, 3),
        (52, 84, 10, 4, 11),
        (96, 75, 10, 4, 11),
        (123, 81, 10, 4, 11),
        (17, 80, 5, 8, 11),
        (136, 90, 5, 8, 11),
        (30, 45, 5, 5, 11),
        (30, 16, 5, 5, 11),
        (30, 33, 5, 4, 11),
        (65, 49, 5, 5, 11),
        (21, 13, 1, 3, 11),
        (34, 85, 1, 2, 11),
        (34, 94, 1, 3, 11),
        (34, 100, 1, 2, 11),
        (91, 26, 1, 2, 10),
        (92, 97, 1, 1, 1),
        (92, 98, 1, 1, 2),
        (26, 109, 4, 3, 1),
        (29, 66, 6, 3, 10),
    ]:
        for iy in range(y, y + h):
            for ix in range(x, x + w):
                paint(ix, iy, c, {13, 14, 15})
    # Restaurar os trechos de terra que se perdiam junto às antigas marcas.
    # O canal de Surf continua nas mesmas linhas ao redor de Sevii.
    for x, y, colors in [
        (162, 98, "BB"),
        (161, 99, "3BB"),
        (160, 100, "33BA3"),
        (160, 101, "4"),
        (164, 101, "A3"),
        (164, 102, "ACC3"),
        (195, 94, "ABA"),
        (195, 95, "3AB3"),
        (194, 96, "A"),
        (194, 97, "A"),
        (195, 98, "34BAC"),
        (192, 80, "ABCCC"),
        (195, 78, "BA"),
        (195, 79, "BB"),
        (157, 68, "AA3"),
        (203, 50, "A"),
        (26, 109, "3"),
        (30, 109, "3"),
        (26, 110, "3"),
        (30, 110, "3"),
        (27, 111, "343"),
        (94, 98, "222"),
        (20, 97, "2222"),
    ]:
        for offset, c in enumerate(colors):
            paint(x + offset, y, int(c, 16), {1, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15})
    # Cor sólida. Reservar a moldura para as marcas com espaço interior.
    for key, x, y, w, h in settlements(rom):
        color = 9 if key in TOWNS else 13
        for j in range(h):
            for i in range(w):
                border = min(w, h) >= 4 and (i in (0, w - 1) or j in (0, h - 1))
                paint(x + i, y + j, 15 if border else color)


def redraw(rom):
    # Vermelho vivo, branco puro e contorno azul-marinho em BGR555.
    # O índice 9 está livre nos dois fundos originais.
    assert all(9 not in read(rom, z) for z in (1, 2))
    for pal in PAL:
        pack_into("<H", rom, pal + 18, 17 << 5 | 31 << 10)
        pack_into("<3H", rom, pal + 26, 31 | 4 << 5 | 8 << 10, 0x7FFF, 4 | 5 << 5 | 10 << 10)

    for scale in (1, 2):
        a = read(rom, scale)
        original = a[:]
        preserved = set(caves(original, scale))
        stride = 224 * scale

        def paint(x, y, color, required=None):
            for dy in range(scale):
                for dx in range(scale):
                    p = (y * scale + dy) * stride + x * scale + dx
                    if p in preserved:
                        if required is None:
                            raise ValueError((scale, x, y, color, "caverna"))
                        continue
                    if required is None or a[p] in required:
                        a[p] = color

        # Tirar só a segunda fileira, sem tocar a principal nem os cruzamentos.
        for x in [*range(116, 121), *range(123, 134), 135]:
            paint(x, 60, 1, {2})
        for y in (62, 63):
            paint(203, y, 1, {2})
        for x in range(109, 114):
            paint(x, 74, 1, {2})

        # O traço marrom tem três colunas. A margem de baixo conserva o
        # terreno do par de origem, sem a antiga paralela em (14..23,67..68).
        for x in range(21, 24):
            for y in (65, 66):
                paint(x, y, 2)
        # Só retirar a tinta de rota no recorte de Moon-Dream.
        for x in range(98, 101):
            for y in range(33, 37):
                paint(x, y, 1, {2})
        # Desligar só as duas verticais assinaladas. Conservar os três ícones.
        for y in range(84, 94):
            paint(16, y, 1, {2})
        for y in range(95, 101):
            paint(17, y, 1, {2})
        for x in range(11, 20):
            paint(x, 94, 2)
        for y in range(98, 102):
            paint(19, y, 2, {1})
        # Rota 104. A faixa em terra vira para leste antes da chegada do Surf.
        # A curva (19,94) chega à moldura do porto pelo norte.
        for y in range(84, 93):
            paint(16, y, 3 if y < 87 or y == 92 else 4)
        for y in range(88, 93):
            paint(17, y, 4 if y in (88, 92) else 5)
            for x in range(18, 21):
                paint(x, y, 11 if x == 19 or y < 90 else 10)
        paint(17, 93, 3)
        paint(18, 93, 4)
        paint(19, 93, 10)
        for y in range(92, 96):
            for x in (20, 21):
                paint(x, y, 11 if x == 21 or y == 93 else 10)
        symbols(rom, a, scale, paint)
        assert all(a[k] == original[k] for k in preserved)
        encode(rom, a, scale)
