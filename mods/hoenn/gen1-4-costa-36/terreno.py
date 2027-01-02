"""Uma saída para a linha horizontal da 36. A passagem da 115 fica ao sul."""
from struct import iter_unpack

NORTH, WEST, MOUTH = (92, 2), (95, 67), (96, 7)
PORT, HALL, ROOM = (37, 8), (96, 114), (96, 115)
SEA, REEF, OUT = 0x1170, 0x15F9, 0x1570


def grid(game, key):
    desc, data, *_ = game.layout(game.lids[key])
    return [list(row) for row in iter_unpack(f"<{desc['width']}H", data)]


def maps(game):
    # A passarela sobre a loja de barcos usava elevação F e comportamento
    # de ponte. Reaproveitar a madeira da ponta do mesmo píer, a pé.
    dock = grid(game, PORT)
    assert dock[15][5:12] == [0xF3F8] + [0xF3F9] * 5 + [0xF3FA]
    dock[15][5:12] = [0x32D3] + [0x32D4] * 5 + [0x32D5]
    yield PORT, dock

    hall, room = grid(game, HALL), grid(game, ROOM)
    for x in (6, 8):
        hall[8][x] = 0x3286
    room[6][10], room[6][14] = 0x3287, 0x3288
    yield HALL, hall
    yield ROOM, room

    west = grid(game, WEST)
    for y in range(17, 25):
        west[y][7] = REEF
    yield WEST, west

    # O banco FRLG da 36 usa água 12B, o de Hoenn usa 170.
    north = grid(game, NORTH)
    assert north[7] == [0x1643] * 32
    north[7][20:25] = [0x112B] * 5
    yield NORTH, north

    a = grid(game, MOUTH)
    # Contornar o oeste pelo lado de dentro, até as duas rochas grandes.
    for y in range(8, 22):
        a[y][:3] = [OUT] * 3
        if y not in (16, 17):
            a[y][3] = REEF
    a[8][:3] = [0x1589] * 3
    a[22][:3] = [OUT] * 3

    # Entre as duas câmeras, deixar apenas água e uma fileira de pedras.
    for y in range(8):
        a[y][22:] = [OUT] * 41
        a[y][50:57] = [REEF] + [SEA] * 5 + [REEF]
    a[8][22:] = [SEA] * 41
    for x in (*range(22, 51), *range(56, 63)):
        a[7][x] = REEF
    for y in range(8):
        a[y][18:22] = [0x669] * 4
        a[y][21] = 0x672
    a[7][21] = 0x67A
    for x in (26, 38, 46, 59):
        a[6][x:x+2] = [0x748, 0x749]
        a[7][x:x+2] = [0x750, 0x751]
    yield MOUTH, a
