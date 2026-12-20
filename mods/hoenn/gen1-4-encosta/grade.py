"""Coordenadas locais de Two Island e da ligação com Cape Brink."""

W, H = 64, 36
BORDER = 0x522000
LAYOUT = 0x13BE41C
LEFT, FRONT, RIGHT, SIDE, TIP = range(0x3DC, 0x3E1)


def coast():
    # 48 x 20 mais a janela externa da câmera. Coordenadas negativas
    # usam o mesmo resto da divisão que o leitor de bordas do jogo.
    tiles = [0x12B] * (W * H)

    def row(y, x, *values):
        for i, cell in enumerate(values):
            tiles[(y % H) * W + (x + i) % W] = cell

    def fill(y, x, end, cell):
        row(y, x, *[cell] * (end - x + 1))

    # Uma só linha de pedras. A costa oeste liga-se a Coast 33 em y=9..16.
    fill(20, 0, 15, 0x243)
    for y in (7, 8, 17, 18, 19):
        row(y, -1, 0x243)

    # Os três patamares da ponta sul viram um de cada vez.
    row(20, 16, SIDE, 0x73, 0x7B)
    fill(20, 19, 26, 0x7C)
    row(20, 27, 0xB3)
    fill(20, 28, 34, 0x71)
    row(20, 35, 0xB2)
    fill(20, 36, 55, 0x7C)
    row(21, 16, SIDE, 0x7B)
    fill(21, 18, 25, 0x7C)
    row(21, 26, 0xB3, 0x7B)
    fill(21, 28, 34, 0x7C)
    row(21, 35, 0x7D, 0xB2)
    fill(21, 37, 55, 0x7C)
    row(22, 16, LEFT)
    fill(22, 17, 24, FRONT)
    row(22, 25, 0xB3, 0x7B)
    fill(22, 27, 35, 0x7C)
    row(22, 36, 0x7D, 0xB2)
    fill(22, 38, 55, FRONT)
    row(23, 25, LEFT)
    fill(23, 26, 36, FRONT)
    row(23, 37, RIGHT)

    # Continuação da encosta a leste, atrás da cerca e das árvores.
    for y in range(-8, 0):
        fill(y, 24, 55, 0x71)
    for y in range(20):
        fill(y, 48, 55, 0x71)
    row(0, 48, 0x7C, 0x7C, 0xB3)
    row(1, 48, 0x7C, 0xB3)
    row(2, 48, 0xB3)
    for y in range(3, 11):
        row(y, 48, 0x70, 0x73)
    row(11, 48, 0xBB)

    # Posição coberta pela grade interna, identificador do mar de Sevii.
    tiles[0] = 0x1643
    return tiles


def edits():
    # Cada edição preserva os seis bits de colisão e altura.
    island = [(15, 19, 0x112C, 0x1000 | TIP), (0, 0, 0x047C, 0x067A)]
    for x in range(1, 25):
        old = 0x047C if x < 8 else 0x04B3 if x == 8 else 0x0471
        island.append((x, 0, old, 0x067B))
    island.append((25, 0, 0x0471, 0x04BB))
    island += [(x, 1, 0x047C, 0x400 | (LEFT if x == 0 else FRONT)) for x in range(6)]
    island.append((6, 2, 0x047B, 0x400 | LEFT))
    cape = []
    for y in range(34, 40):
        cape.append((0, y, 0x04BA if y == 34 else 0x0471, 0x0674))
        cape.append((1, y, 0x04BB if y == 34 else 0x0471, 0x0473))
    return {(37, 13): island, (37, 47): cape}
