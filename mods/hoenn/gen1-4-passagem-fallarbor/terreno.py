"""Uma entrada no traçado já existente de Cinnabar e uma só enseada na Rota 104."""

from struct import iter_unpack

RIVER, MOUTH, CHANNEL = (0, 29), (96, 7), (96, 8)
NORTH, SOUTH = (92, 2), (92, 69)
PORT, GATE, EAST = (37, 8), (91, 82), (91, 60)
BEACH, BEND, STRAIT, ISLE = (0, 19), (93, 93), (94, 16), (94, 28)
SEA, WALL, OUT = 0x1170, 0x15F9, 0x1570


def grid(game, key):
    info, blocks, *_ = game.layout(game.lids[key])
    return [list(row) for row in iter_unpack(f"<{info['width']}H", blocks)]


def maps(game):
    # Coordenadas relativas à Rota 114. A curva fica em (-24,8), o canal
    # em (-14,-17) e a Sea202 em (-15,-25). Só há um caminho até o T.
    old = grid(game, MOUTH)
    mouth = [[OUT] * 24 for _ in range(32)]
    for y in range(32):
        row = mouth[y]
        if y < 8:
            row[10:17] = [WALL, *([SEA] * 5), WALL]
            row[17:24] = old[y][56:63]
            row[16] = 0x1592
            row[17] = [0x066B, 0x0673, 0x060E, 0x071E, 0x066A, 0x0672, 0x0672, 0x067A][
                y
            ]
        elif y == 8:
            row[10:17] = [WALL, *([SEA] * 6)]
            row[16:24] = [0x1188] + [0x1189] * 7
        elif y == 9:
            row[10:24] = [WALL, *([SEA] * 13)]
        elif y == 10:
            row[11:24] = [WALL, *([SEA] * 5), *([0x1199] * 7)]
        else:
            if y == 11:
                row[12:16] = [WALL] * 4
            row[16:] = old[y][35:39] + old[y][59:63]
    yield MOUTH, mouth
    yield CHANNEL, [[WALL, *([SEA] * 5), WALL] for _ in range(25)]
    north = grid(game, NORTH)
    north[7][2:7] = [0x112B] * 5
    yield NORTH, north
    south = grid(game, SOUTH)
    south[0][2:6] = [WALL] * 4
    yield SOUTH, south

    # As duas grades se sobrepõem em uma linha. O fundo da Sea160
    # reproduz a borda da cidade. A pedra fica uma casa depois do barco.
    port, east = grid(game, PORT), grid(game, EAST)
    east[0][:10] = [t | 0x400 for t in port[19][14:24]]
    east[1][:10] = [0x1643] * 10
    yield EAST, east

    beach, bend = grid(game, BEACH), grid(game, BEND)
    # Uma só enseada até a curva da ilha. A Rota 104 acompanha as
    # duas salas a oeste, sem a parede duplicada no meio da água.
    for y in range(23, 32):
        bend[y][31] = SEA
        beach[y + 27][:2] = [SEA, SEA]

        for x in range(20, 25):
            bend[y][x] = SEA
    for y in range(59, 66):
        beach[y][:2] = [SEA, SEA]
    beach[66][:2] = [WALL, SEA]
    yield BEACH, beach
    yield BEND, bend
    strait = grid(game, STRAIT)
    for row in strait:
        row[12] = row[16] = row[23] = SEA
    yield STRAIT, strait
    isle = grid(game, ISLE)
    for y in range(8):
        isle[y][14] = isle[y][18] = SEA
    isle[7][14:18] = [SEA] * 4
    yield ISLE, isle
