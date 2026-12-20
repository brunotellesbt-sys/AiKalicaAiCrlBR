"""Copas completas no contorno aprovado da Rota 97."""

from struct import pack_into, unpack_from

# Pares de fundo e primeiro plano dos blocos nativos.
CROWNS = (
    (0x133, 14),
    (0x133, 15),
    (0x132, 15),
    (0x132, 14),
    (0x134, 15),
    (0x24, 15),
    (0x25, 14),
)
FIRST = 0x22B


def prepare(source):
    from campanha import pointer

    rom = bytearray(source)
    for bank in (0x10B81E0, 0x10B8960):
        p = pointer(rom, bank + 12)
        attrs = pointer(rom, bank + 16)
        for idx, (ground, top) in enumerate(CROWNS, FIRST):
            target = p + idx * 16
            if any(rom[target : target + 16]) or any(
                rom[attrs + 4 * idx : attrs + 4 * idx + 4]
            ):
                raise ValueError(f"Bloco ocupado {idx:#x}")
            base = unpack_from("<4H", rom, p + ground * 16)
            crown = unpack_from("<4H", rom, p + top * 16 + 8)
            pack_into("<8H", rom, target, *base, *crown)
    return bytes(rom)


def forest(a):
    def full(x, y):
        for i in (x, x + 1):
            ground = a[y][i] & 1023
            top = 14 + i - x
            if ground not in (1, 8, 9, 14, 15):
                top = FIRST + CROWNS.index((ground, top))
            a[y][i] = 0x400 | top
        for j in range(y + 1, 80):
            if j == y + 1:
                tile = 0x1E
            elif x >= 30 and j == 79:
                tile = 0x24
            else:
                tile = 0x14 if (j - y) % 2 == 0 else 0x1C
            a[j][x : x + 2] = [0x400 + tile, 0x401 + tile]

    for i, y in enumerate([73, 73, 73, 71, 71, 71, 71, 73, 75]):
        full(i * 2, y)
    # Uma árvore entre as duas diagonais, atrás das copas da frente.
    a[73][29:31] = [0x62E, 0x62F]
    a[74][28:32] = [0x401, 0x41E, 0x41F, 0x534]
    a[75][28:32] = [0x401, 0x424, 0x425, 0x401]
    for x, y in ((26, 75), (28, 75), (30, 75), (32, 77)):
        full(x, y)
