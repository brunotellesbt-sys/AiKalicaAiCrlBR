"""Abrir a divisa oeste sem alterar a saída sul da foz."""

from struct import iter_unpack

MOUTH, WEST = (96, 7), (95, 67)
PORT, EAST = (37, 8), (91, 60)
BEACH = (0, 19)
SEA, WALL = 0x1170, 0x15F9


def grid(game, key):
    info, blocks, *_ = game.layout(game.lids[key])
    return [list(row) for row in iter_unpack(f"<{info['width']}H", blocks)]


def maps(game):
    # As duas margens já são vizinhas. A linha 8 da foz corresponde à
    # linha 17 da Sea211. Preservar o traçado e o acesso sul do #400.
    mouth, west = grid(game, MOUTH), grid(game, WEST)
    mouth[8][:5] = [0x1189] * 5
    for y in range(8, 16):
        if y > 8:
            mouth[y][:5] = [SEA] * 5
        west[y + 9][7] = SEA
    # A coluna 7 da Sea211 já limita o lado de baixo. Conservar
    # os rochedos inteiros e fechar a curva ao fim da sobreposição.
    for y in range(16, 22):
        width = 3 if y < 18 else 5
        mouth[y][:width] = [SEA] * width
    mouth[22][:3] = [WALL] * 3
    yield MOUTH, mouth
    yield WEST, west

    # As duas grades se sobrepõem em uma linha. O fundo da Sea160
    # reproduz a borda da cidade. A pedra fica uma casa depois do barco.
    port, east = grid(game, PORT), grid(game, EAST)
    east[0][:10] = [t | 0x400 for t in port[19][14:24]]
    east[1][:10] = [0x1643] * 10
    yield EAST, east

    # Manter a fileira da Sea393 em x=31 e os dois corredores originais.
    # Remover a cópia da Rota 104 e sua margem invisível. No fim da
    # conexão, contornar a quina até a coluna original da praia.
    beach = grid(game, BEACH)
    for y in range(50, 66):
        beach[y][:2] = [SEA, SEA]
    beach[66][:2] = [WALL, SEA]
    yield BEACH, beach
