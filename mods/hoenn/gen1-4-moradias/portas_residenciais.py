"""Plantas de fachada do próprio bairro. Coordenadas são as das soleiras."""

# (x, y, andares). A contagem considera as fileiras de janelas, sem o telhado.
PORTAS = {
    2: [(25, 44, 1)],
    3: [(38, 14, 1)],
    4: [(32, 46, 2)],
    484: [(32, 28, 1)],
    486: [(19, 6, 1), (26, 6, 1)],
    487: [
        (6, 11, 4),
        (21, 11, 4),
        (35, 11, 2),
        (39, 11, 2),
        (43, 11, 2),
        (45, 21, 2),
        (49, 21, 2),
        (5, 29, 2),
        (17, 29, 2),
        (21, 34, 3),
        (33, 29, 2),
        (45, 29, 2),
        (14, 36, 2),
        (8, 35, 1),
    ],
    489: [(14, 4, 1)],
    609: [
        (18, 14, 2),
        (26, 14, 2),
        (51, 11, 1),
        (19, 21, 2),
        (23, 21, 1),
        (43, 21, 1),
        (21, 29, 3),
        (26, 29, 3),
        (40, 29, 3),
        (45, 29, 3),
        (19, 38, 2),
        (28, 38, 1),
        (32, 38, 2),
        (36, 38, 2),
        (47, 38, 2),
        (20, 43, 1),
        (24, 43, 1),
        (28, 43, 1),
        (40, 43, 1),
        (44, 43, 1),
        (48, 43, 1),
    ],
    8: [(23, 5, 1), (28, 4, 1), (31, 4, 1), (43, 41, 1), (47, 44, 1)],
}


def draw(lid, a, events):
    old = [row[:] for row in a]

    def vacant(x, y, w, h, ground):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if old[j][i] not in ground or (i, j) in events:
                    raise ValueError(f"J{lid} terreno ocupado em {i},{j}")

    def copy(x, y, w, h, X, Y):
        for j in range(h):
            a[Y + j][X : X + w] = old[y + j][x : x + w]

    def grass(x, y, w, h):
        for j in range(y, y + h):
            for i in range(x, x + w):
                a[j][i] = 0x3008 + (i + j) % 2

    def blue(x, y, w):
        a[y][x : x + w] = [0x302C] + [0x302D] * (w - 2) + [0x302F]
        a[y + 1][x : x + w] = [0x434, 0x435] + [0x436] * (w - 3) + [0x437]
        a[y + 2][x : x + w] = [0x43C, 0x43D] + [0x43E] * (w - 3) + [0x43F]

    lawn = {0x3001, 0x3008, 0x3009, 0x3010, 0x3011}
    if lid == 8:
        # Os terraços isolados acabam na falésia. Só substituir a parte
        # ocupada pela casa. Recuperar a parede original atrás das cúpulas.
        for x, y in ((52, 4), (55, 5), (53, 12), (54, 19), (1, 20), (54, 37)):
            assert old[y - 4][x] in (0x639, 0x63B, 0x3238)
            a[y - 4][x] = 0x6E1 if old[y - 4][x] == 0x639 else 0x32D9
            for j in range(y - 3, y + 1):
                a[j][x - 1 : x + 2] = [0x32D9] * 3
        for x, y in ((3, 9), (57, 20), (5, 21), (2, 27)):
            for j in range(y - 3, y + 1):
                a[j][x - 1 : x + 2] = [0x32D9] * 3
        # Repor apenas os segmentos que antes ficavam ocultos sob telhados.
        # São prolongamentos das paredes incidentes nos dois lados da casa.
        a[6][2:5] = [0x6E1] * 3
        a[18][4:7] = [0x6E1, 0x6E1, 0x6E2]
        a[24][1:3] = [0x6E1, 0x6E2]
        a[1][51:54] = [0x6E1, 0x6E1, 0x6D4]
        a[2][53:57] = [0x6E0, 0x6E1, 0x6E1, 0x6E1]
        a[9][52:55] = [0x6E1] * 3
        a[10][52:55] = [0x6E0, 0x6E1, 0x6E1]
        a[16][53:56] = [0x6E1] * 3
        for x, y in ((23, 5), (28, 4)):
            copy(8, 16, 3, 2, x - 1, y - 1)
        copy(47, 24, 3, 2, 30, 3)
        for x, y in ((43, 41), (47, 44)):
            vacant(x - 1, y - 3, 3, 4, {0x3001})
            copy(47, 22, 3, 4, x - 1, y - 3)
            # O beiral permite passar por trás, como na casa (51,36).
            a[y - 3][x - 1 : x + 2] = [0x3205, 0x3206, 0x3207]
    elif lid == 487:
        # Atrás do prédio de três pisos só ficaram o telhado e uma janela.
        # Reconstituir os dois pisos do modelo contíguo em grama livre.
        vacant(13, 32, 4, 5, lawn)
        copy(16, 25, 4, 5, 13, 32)
        grass(20, 26, 4, 3)
        # O telhado da frente era sobreposto ao fundo da casa presa.
        a[29][20:24] = [0x32D9, 0x32DA, 0x32DB, 0x32DC]
        # Casa azul do cercado junto ao lago. Manter água e cerca intactas.
        vacant(6, 33, 6, 3, lawn)
        grass(24, 16, 6, 3)
        copy(24, 16, 6, 3, 6, 33)
        a[35][7:11] = [0x43E, 0x43D, 0x406, 0x407]
        for x, y, n in PORTAS[lid]:
            if x == 6:
                a[11][6] = 0x43D
            elif n == 4:
                copy(29, 10, 3, 2, x - 1, y - 1)
            elif n >= 2:
                copy(36, 28, 3, 2, x - 1, y - 1)
    elif lid == 609:
        # Abrir a calçada *atrás* da grade. São três fileiras de janelas
        # mesmo nos prédios estreitos. Reservar uma ligação ao norte em x19.
        for x, w in ((20, 4), (24, 5), (38, 5), (43, 5)):
            a[25][x : x + w] = [0x3281] + [0x3282] * (w - 2) + [0x3283]
            a[26][x : x + w] = [0x690, 0x691] + [0x692] * (w - 4) + [0x693, 0x694]
            for j in (27, 28, 29):
                b = 0x6A0 if j == 29 else 0x698
                a[j][x : x + w] = [b, b + 1] + [b + 2] * (w - 4) + [b + 3, b + 4]
            a[30][x : x + w] = [0x32E9] * w
        for j in range(25, 31):
            a[j][19] = 0x32E9
        # A linha sul sobe para o piso vazio. 30E/30F são as mesmas
        # pontas das árvores, agora sobre o calçamento das laterais.
        for x in (19, 23, 27, 39, 43, 47):
            vacant(x, 40, 4, 1, {0x32E9})
            copy(22, 18, 4, 4, x, 40)
            a[44][x : x + 4] = [0x330F, 0x330E] * 2
        for x, y, n in PORTAS[lid]:
            if n == 3 and x != 21:
                copy(42, 37, 3, 2, x - 1, y - 1)
            elif n == 1:
                a[y][x - 1 : x + 2] = [0x6AE, 0x684, 0x68C]
            else:
                copy(21, 13, 3, 2, x - 1, y - 1)
    elif lid == 489:
        vacant(13, 2, 4, 3, lawn)
        blue(13, 2, 4)
    elif lid == 3:
        vacant(36, 10, 4, 1, {0x3001})
        copy(36, 11, 4, 5, 36, 10)
        a[15][36:40] = [0x300E, 0x300F, 0x3001, 0x3001]
        copy(32, 13, 1, 2, 38, 13)
    elif lid == 4:
        copy(33, 18, 1, 2, 32, 45)
    elif lid == 2:
        copy(21, 43, 1, 2, 25, 43)
    elif lid == 484:
        a[27][32:35] = [0x690, 0x6B1, 0x6B1]
        a[28][32:35] = [0x698, 0x6B6, 0x6B7]
    elif lid == 486:
        for x in (19, 26):
            copy(9, 5, 1, 2, x, 5)
    else:
        raise ValueError(lid)
    return [
        (x, y, old[y][x], z)
        for y, row in enumerate(a)
        for x, z in enumerate(row)
        if old[y][x] != z
    ]
