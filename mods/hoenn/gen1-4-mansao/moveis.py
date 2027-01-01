"""Parquê, tapeçaria e cama de madeira próprios da residência. Sem banco global."""
from struct import pack, pack_into
from campanha import pointer
from build_gen1_4_good_rod import address


def cor(hexadecimal):
    r, g, b = bytes.fromhex(hexadecimal)
    return r // 8 | (g // 8 << 5) | (b // 8 << 10)


def cama():
    # Uma metade de cada linha. A outra usa o espelhamento horizontal do GBA.
    cabeceira = [
        "0000000000000000", "0000000000000000",
        "0000000000000000", "0000000000000011",
        "0000000000011122", "0000000001122333",
        "0000000012233444", "0000000123344333",
        "0001111223433222", "0014341234322333",
        "0013431234323333", "0001311234323333",
        "0001421111111111", "0001432677777777",
        "0001432677888888", "0001432678999999",
    ]
    colcha = [
        "0001432678999999", "0001432678999999",
        "0001322677888888", "0012226666777777",
        "0013267777777777", "0013678888888888",
        "0013678888888888", "00136bbccccccccc",
        "0013abbaaaaaaaaa", "0013abbadddddddd",
        "0013abbadbbbbbbb", "0013abbadbcbcccc",
        "0013abbadbbbbbbb", "0013abbadbbbbbbb",
        "0013abbadbcbcbcb", "0013abbadbbbbbbb",
    ]
    pe = [
        "0013abbadbbbbbbb", "0013abbadbcbcccc",
        "0013abbadbbbbbbb", "0013abbadddddddd",
        "0013abbaaaaaaaaa", "0011111111111111",
        "0143414444444444", "0134313333333333",
        "0014122222222222", "0014313333333333",
        "0014312222222222", "0013221111111111",
        "0012216666666666", "0011166666666666",
        "0000000000000000", "0000000000000000",
    ]
    art = bytearray()
    for rows in (cabeceira, colcha, pe):
        for y in (0, 8):
            for x in (0, 8):
                for row in rows[y:y+8]:
                    for i in range(x, x+8, 2):
                        art.append(int(row[i+1] + row[i], 16))
    # LZ77 de literais. Não permitir leitura além dos doze tiles da cama.
    return pack("<I", len(art)*256+16) + b"".join(
        b"\0" + art[i:i+8] for i in range(0, len(art), 8)
    )


def bancos(data, layout, add):
    p = pointer(data, layout + 16)
    q = pointer(data, p + 8)
    pal = bytearray(data[q:q+224])
    for index, start, colors in (
        (0, 11, "508078 88b8a0"),
        (1, 5, "b88860 f0d8a8"),
        (1, 9, "703830 985038 b87048 d89860 f0c080"),
        (2, 5, "a83848"),
        (6, 0, "000000 402830 603038 904830 d09048 f8c060 702830 b09088 f0d8b8 fff8e0 802838 a83848 d85858 f0c060"),
    ):
        for i, rgb in enumerate(colors.split(), start):
            pack_into("<H", pal, index*32 + 2*i, cor(rgb))
    primary = data[p:p+8] + address(add(pal)) + data[p+12:p+24]
    blocks = bytearray()
    for y in range(3):
        t = 0x6280 + 4*y
        for side in range(2):
            top = [(t+i) ^ (0x401 if side else 0) for i in range(4)]
            blocks.extend(pack("<8H", *([0x2018]*4 + top)))
    q = pointer(data, layout + 20)
    secondary = (bytes([1, 1, 0, 0]) + address(add(cama())) + data[q+8:q+12]
                 + address(add(blocks)) + address(add(pack("<6I", *([0x20000000]*6))))
                 + bytes(4))
    return address(add(primary)) + address(add(secondary))
