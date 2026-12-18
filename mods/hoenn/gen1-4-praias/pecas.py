"""Montar a orla com as referências animadas do próprio banco primário."""

from struct import pack, unpack_from

# Apenas posições livres nas tabelas de blocos e de atributos. As chaves
# a, b, c e d indicam mar apenas na diagonal NO, NE, SO e SE.
HOENN = dict(
    zip(
        ("NW", "NE", "W", "E", "SW", "S", "SE", "a", "b", "c", "d"),
        (0x370, 0x378, 0x380, 0x388, 0x38F, 0x390, 0x397, 0x398, 0x39F, 0x3BE, 0x3BF),
    )
)
KANTO = {"c": 0x3CA, "d": 0x3CB, "W": 0x3CC, "E": 0x3CD, "S": 0x3CE, "NE": 0x3CF}
FRLG = {"c": 0x12D, "d": 0x12E, "W": 0x114, "E": 0x116, "S": 0x11D, "NE": 0x10E}


def ptr(data, offset):
    return unpack_from("<I", data, offset)[0] - 0x8000000


def shore(data, blocks, side):
    def words(mid):
        return unpack_from("<8H", data, blocks + 16 * mid)

    # O litoral de Emerald divide cada margem entre a areia e o mar.
    # Nas ilhotas compactas a curva inteira cabe na casa de terra. O fundo
    # animado vem do oceano e só o primeiro plano recebe espuma e areia.
    sand = words(0x124)
    sea = words(0x170)
    result = list(sand)
    for i, (north, west, corner, q) in enumerate(
        [("N", "W", 0x11B, 1), ("N", "E", 0x11D, 0), ("S", "W", 0x12B, 1), ("S", "E", 0x12D, 0)]
    ):
        if north in side and west in side:
            edge = words(corner)[4 + q]
        elif north in side:
            edge = words(0x11C if north == "N" else 0x12C)[4 + (i % 2)]
        elif west in side:
            edge = words(0x123 if west == "W" else 0x125)[4 + (i // 2) * 2 + q]
        elif "abcd"[i] in side:
            edge = words(0x146)[4] ^ (0x400 if i % 2 == 0 else 0) ^ (0x800 if i >= 2 else 0)
        else:
            continue
        result[i], result[4 + i] = sea[i], edge
    return pack("<8H", *result)


def prepare(data, entries):
    from build_gen1_4_good_rod import map_header

    out = bytearray(data)
    writes = {}
    for key, cells in entries.items():
        if key == "37.44":
            continue
        g, n = map(int, key.split("."))
        layout = ptr(data, map_header(data, (g << 8) | n))
        primary, secondary = (ptr(data, layout + i) for i in (16, 20))
        p = ptr(data, primary + 12)
        s, a = (ptr(data, secondary + i) for i in (12, 16))
        emerald = primary == 0x10B9050
        cut, stride, sand = (512, 2, 0x124) if emerald else (640, 4, 0x115)
        attr = ptr(data, primary + 16) + stride * sand
        for side, mid in (HOENN if emerald else KANTO).items():
            if not any(new == 0x3000 + mid for _, _, _, new in cells):
                continue
            if emerald:
                body = shore(data, p, side)
            else:
                start = p + 16 * FRLG[side]
                body = data[start : start + 16]
            for offset, payload in [
                (s + 16 * (mid - cut), body),
                (a + stride * (mid - cut), data[attr : attr + stride]),
            ]:
                if (
                    any(data[offset : offset + len(payload)])
                    or writes.setdefault(offset, payload) != payload
                ):
                    raise ValueError(f"Bloco em uso em {offset:#x}")
                out[offset : offset + len(payload)] = payload
    return bytes(out)
