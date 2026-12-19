"""Fundos de telhado e transições da costa. Coordenadas locais, grupo 37."""
from struct import pack_into, unpack_from


def corner(rom, primary, secondary):
    """Junta a rocha e a telha sobre a água animada no quadrante superior esquerdo."""
    from build_gen1_4_good_rod import pointer
    from smol import decode

    bank = pointer(rom, secondary + 4)
    chips = decode(rom, bank)
    rock = decode(rom, pointer(rom, primary + 4))[0x8e*32:0x8f*32]
    roof = chips[(0x38b-640)*32:(0x38c-640)*32]

    # A paleta 12 das tábuas só usa as cores 0..8. Copiar exatamente os
    # quatro tons da encosta e os três do telhado para as posições livres.
    colors = pointer(rom, primary + 8)
    palette = pointer(rom, secondary + 8) + 12*32
    assert not any(rom[palette+18:palette+32])
    shades = [(1, i) for i in (11, 12, 13, 14)] + [(2, i) for i in (6, 10, 11)]
    for n, (pal, idx) in enumerate(shades, 9):
        src = colors + 32*pal + 2*idx
        rom[palette+2*n:palette+2*n+2] = rom[src:src+2]

    merged = bytearray(32)
    for i, (a, b) in enumerate(zip(rock, roof, strict=True)):
        for shift in (0, 4):
            stone, tile = (a >> shift) & 15, (b >> shift) & 15
            if tile or stone:
                source = (2, tile) if tile else (1, stone)
                merged[i] |= (9 + shades.index(source)) << shift

    # No banco Smol de Seven, o último comando preenche os nove tiles
    # vazios 3F7..3FF. Gravar um literal e manter os oito restantes zerados.
    header, meta = unpack_from("<II", rom, bank)
    symbols = (header >> 18)*2
    size = meta >> 19
    start = bank + 8 + symbols
    end = start + size
    assert (bank, header & 15, symbols, size) == (0x4677b4, 1, 4278, 2188)
    assert rom[end-3:end] == bytes([143, 1, 1]) and not any(rom[end:end+36])
    assert not any(chips[-9*32:])
    stream = rom[start:end-3] + bytes([0, 16, 127, 1])
    rom[start-2:end+33] = merged + bytes(2) + stream
    pack_into("<II", rom, bank, header + (16 << 18), meta + (1 << 19))
    assert decode(rom, bank) == chips[:-9*32] + merged + bytes(8*32)


def apply(source):
    from build_gen1_4_good_rod import pointer, map_header
    rom = bytearray(source)

    def layout(b):
        return pointer(rom, map_header(rom, 0x2500 | b))

    def bank(b):
        return pointer(rom, layout(b) + 20)

    def grid(b, x, y, old, new):
        header = layout(b)
        width, height = unpack_from("<II", rom, header)
        assert 0 <= x < width and 0 <= y < height
        p = pointer(rom, header + 12) + 2 * (width*y + x)
        value, = unpack_from("<H", rom, p)
        assert value & 1023 == old, (b, x, y, hex(value))
        pack_into("<H", rom, p, (value & 0xfc00) | new)

    def tile(b, t):
        start = pointer(rom, bank(b) + 12)
        if t < 640:
            start = pointer(rom, pointer(rom, layout(b) + 16) + 12)
        return start + (t - 640 if t >= 640 else t) * 16

    def roof(b, dest, model, base):
        p = tile(b, dest)
        if dest != model:
            assert not any(rom[p:p+16])
            attributes = pointer(rom, bank(b) + 16)
            assert unpack_from("<I", rom, attributes + (dest-640)*4)[0] == 0
        rom[p:p+8] = base
        old = tile(b, model)
        rom[p+8:p+16] = rom[old+8:old+16]

    def ground(b, t):
        return rom[tile(b, t):tile(b, t)+8]

    water = ground(13, 0x12b)
    sand = ground(16, 0x115)
    # Cinnabar. Continuação do caminho sob o laboratório e da curva à direita.
    roof(8, 0x3e4, 0x3e4, ground(8, 0xd9))
    roof(8, 0x3e5, 0x3e5, ground(8, 0xd9))
    roof(8, 0x3e6, 0x3e6, ground(8, 0xd9))
    grid(8, 11, 11, 0xd2, 0xda)
    for x, model, edge in [(6,0xda,0xff), (7,8,0xd1), (8,9,0xd1),
                           (9,0x2b6,0xd1), (10,0x2b7,0xd1), (11,8,0xd2)]:
        dest = 0x3c4 + x - 6
        base = ground(8, model)[:4] + ground(8, edge)[:4]
        roof(8, dest, model, base)
        attr = pointer(rom, bank(8) + 16)
        if model >= 640:
            at = attr + 4*(dest-640)
            src = attr + 4*(model-640)
            rom[at:at+4] = rom[src:src+4]
        grid(8, x, 10, model, dest)
    # Peças compartilhadas. A ponta da praia de Three continua sobre areia.
    for i in range(3):
        roof(13, 0x3f0+i, 0x3a4+i, water)
    for b, x, y, count in [(13, 2, 8, 7), (46, 22, 0, 7), (49, 4, 13, 3)]:
        for j in range(count):
            i = 0 if j == 0 else 2 if j == 6 else 1
            grid(b, x+j, y, 0x3a4+i, 0x3f0+i)

    # O par Four/Five usa um banco curto realocado. Três peças novas cabem
    # antes dos gráficos, deslocando somente os atributos do próprio banco.
    addr = bank(15)
    assert addr == bank(16) and pointer(rom, addr+16) == 0x464300
    assert not any(rom[0x4645c0:0x464600])
    rom[0x464330:0x464600] = rom[0x464300:0x4645c0] + bytes(16)
    rom[0x464300:0x464330] = bytes(48)
    pack_into("<I", rom, addr+16, 0x08464330)
    for i in range(3):
        roof(15, 0x330+i, 0x31a+i, water)
        roof(16, 0x31a+i, 0x31a+i, sand)
    for j in range(7):
        i = 0 if j == 0 else 2 if j == 6 else 1
        grid(15, 2+j, 28, 0x31a+i, 0x330+i)

    # Six tem cerca sobre a margem. Seven tem paredão à esquerda e mar
    # aberto à direita. A parte de baixo das tábuas não invade o telhado.
    shore = rom[tile(18, 0x26b)+8:tile(18, 0x26b)+12] + water[4:]
    for i in range(3):
        roof(18, 0x373+i, 0x373+i, shore)
    # Seven usa mar nos dois cantos, inclusive na ponta junto à escada.
    for i in (0, 1, 2):
        roof(17, 0x3f0+i, 0x373+i, water)
    corner(rom, pointer(rom, layout(17) + 16), bank(17))
    # 3F0 é exclusivo desse canto. A metade direita segue o bloco vizinho.
    edge = tile(17, 0x3f0)
    rom[edge+2:edge+4] = shore[2:4]
    pack_into("<H", rom, edge + 8, 0xc3f7)
    # A última coluna da escada terminava sobre o telhado.
    header = layout(17)
    pos = pointer(rom, header + 12) + 2*(12*24+17)
    assert unpack_from("<HH", rom, pos) == (0x3089, 0x047c)
    pack_into("<H", rom, pos, 0x047c)
    grid(17, 17, 13, 0x373, 0x3f0)
    for x in range(21, 24):
        i = 2 if x == 23 else 1
        grid(17, x, 13, 0x373+i, 0x3f0+i)

    # A parede da Rota 25 desce até os dois últimos blocos da casa.
    rock = ground(44, 0x7c)[4:] + water[4:]
    roof(44, 0x2ec, 0x30c, rock)
    roof(44, 0x30d, 0x30d, rock)
    grid(44, 66, 6, 0x30c, 0x2ec)

    # One. A escarpa começa na areia, sem retalho de grama entre as rochas.
    for x, y, old, new in [(18,12,0x1ea,0x115), (18,13,0x1e5,0x115),
                           (19,13,0x1ea,0x115), (18,14,0x68,0x98),
                           (19,14,0x387,0x99), (17,15,0x7a,0x7d), (18,15,0x70,0x73)]:
        grid(12, x, y, old, new)
    # Two. Fechar a península e seguir a face da montanha até o limite sul.
    for x in (6, 8):
        grid(13, x, 3 if x == 6 else 7, 0x12b, 0x123)
    for y in range(3, 8):
        grid(13, 7, y, 0x12b, {3:0x121, 7:0x130}.get(y, 0x12c))
    grid(13, 15, 14, 0x128, 0x124)
    for y in range(15, 20):
        grid(13, 15, y, 0x12b, 0x12c)
    # Sevault. O cercado e as flores terminavam em uma linha sem barranco.
    for y in range(4, 9):
        grid(59, 11, y, 0x273, 0x272)
    return bytes(rom)
