"""Bordas formadas por quadrantes dos próprios bancos da Rota 115 e de Seven."""

from struct import pack_into, unpack_from


def bank(buf, layout, cut, stride, expected):
    from mapa import pointer

    primary = pointer(buf, layout + 16)
    secondary = pointer(buf, layout + 20)
    assert secondary == expected

    def tile(mid):
        return unpack_from("<8H", buf, pointer(buf, primary + 12) + 16 * mid)

    def store(mid, like, words):
        start = pointer(buf, secondary + 12) + 16 * (mid - cut)
        attr = pointer(buf, secondary + 16) + stride * (mid - cut)
        if any(buf[start : start + 16]) or any(buf[attr : attr + stride]):
            raise ValueError(f"Metatile ocupado em {secondary:#x}, bloco {mid:#x}")
        pack_into("<8H", buf, start, *words)
        src = pointer(buf, primary + 16) + stride * like
        buf[attr : attr + stride] = buf[src : src + stride]

    return tile, store


def prepare(buf, game):
    from mapa import pointer

    # A câmera no canal lê a faixa da Rota 115 usando o banco do canal.
    assert pointer(buf, game.layouts[1835] + 20) == pointer(buf, game.layouts[31] + 20)
    tile, store = bank(buf, game.layouts[31], 512, 2, 0x10B8FA8)
    store(0x3EA, 0xE, tile(0x124)[:4] + tile(0xE)[4:])
    # Água a noroeste. Continuar a espuma vertical por cima e horizontal
    # pela esquerda. O quarto de curva é o oposto da peça 146.
    curve = (0, tile(0x123)[5], tile(0x11C)[5] ^ 0x400, tile(0x146)[4] ^ 0xC00)
    store(0x3EB, 0x124, tile(0x170)[:4] + curve)

    # Frente do cais em Seven. A meia fileira superior continua surfável.
    # A inferior une o topo úmido à face de rocha acima da escada.
    tile, store = bank(buf, game.layouts[657], 640, 4, 0x10B81F8)
    ridge = tile(0x27B)
    for mid, sea in ((0x3F3, 0x272), (0x3F4, 0x273)):
        store(mid, sea, tile(sea)[:6] + ridge[4:6])
    cliff = tile(0x71)
    for mid, face in (
        (0x3F5, tile(0x79)[6:]),
        (0x3F6, cliff[6:]),
        (0x3F9, tile(0xB3)[2:4]),
        (0x3FA, tile(0x73)[2:4]),
    ):
        store(mid, 0x71, cliff[:4] + ridge[6:] + face)
    side = tile(0x70)
    store(0x3F8, 0x71, cliff[:4] + (side[4], cliff[5], side[6], cliff[7]))
