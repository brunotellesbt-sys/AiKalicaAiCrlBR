"""Margens da foto de 35 × 11 blocos, sul da Rota 97."""

from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from, iter_unpack
from campanha import pointer
from mapa import unpack_tiles, terrain

BASE = Path(__file__).resolve().parent.parent
preview = run_path(str(BASE / "gen1-4-margens-naturais/mata.py"))
lz77 = run_path(str(BASE / "gen1-4-porto-celadon/montar.py"))["lz77"]
PRIMARY = (0x10B81E0, 0x10B8960)
ART = 0x153C000
FIRST = 0x1E6


def check_slots(game):
    # A arte é comum aos dois lados da divisa. Conferir referências nas
    # grades, bordas e bancos secundários antes de ocupar espaços vazios.
    keys = set()
    for lid, layout in game.layouts.items():
        if pointer(game.data, layout + 16) not in PRIMARY:
            continue
        _, _, grid, border, *_ = terrain(game.data, layout)
        if any(0x22B <= n & 1023 <= 0x23F for (n,) in iter_unpack("<H", grid + border)):
            raise ValueError(f"Metatile em uso em J{lid}")
        keys.update(game.banks[lid, i].split("_")[1] for i in (0, 1))
    for key in keys:
        if any(
            FIRST <= n & 1023 < FIRST + 10
            for (n,) in iter_unpack("<H", game.resources[key][1])
        ):
            raise ValueError(f"Gráfico em uso em {key}")


def bank(source):
    rom = bytearray(preview["prepare"](source))
    art = bytearray(unpack_tiles(source, 0x1169F64))
    assert len(art) == 640 * 32

    def tile(i, f):
        start = i * 32
        assert not any(art[start : start + 32])
        for y in range(8):
            for x in range(8):
                art[start + y * 4 + x // 2] |= f(x, y) << ((x % 2) * 4)

    # A cobertura acompanha a diagonal entre os blocos. Zero deixa a água
    # animada transparecer. A paleta 1 é a mesma dos barrancos de Kanto.
    def slope(x, y):
        edge = (1, 2, 4, 5, 5, 6, 7, 7, 8, 10, 11, 12, 12, 13, 14, 16)[y]
        dist = edge - 1 - x
        if dist < 0:
            return 0
        rock = (
            "edcbba",
            "eddbba",
            "eedcca",
            "eccbaa",
            "edccba",
            "eedcba",
            "edccbb",
            "edcbaa",
        )
        if dist < 6:
            return int(rock[y % 8][dist], 16)
        return 15

    for i in range(4):
        tile(FIRST + i, lambda x, y: slope(x + 8 * (i % 2), y + 8 * (i // 2)))
    tile(FIRST + 4, lambda x, y: slope(x - 8, y))

    # A curva termina embaixo da copa. O quadrante superior esquerdo da
    # copa é vazio, portanto nele o rochedo pode ficar sobre o mar.
    def steep(x, y):
        start = (7, 6, 5, 5, 4, 4, 4, 3, 3, 2, 2, 2, 1, 1, 0, 0)[y]
        return slope((1, 2, 4, 5, 5, 6, 7, 7)[y % 8] - 1 - (x - start), y % 8)

    tile(FIRST + 5, lambda x, y: steep(x, y))
    tile(FIRST + 6, lambda x, y: steep(x, y + 8))
    tile(
        FIRST + 7,
        lambda x, y: (11, 11, 15, 15, 15, 15, 15, 15)[y] if x < 2 else slope(-x - 1, y),
    )
    # A copa de trás usa o plano inferior. Onde a folha original era
    # transparente, manter grama (cor 13) em vez de revelar o fundo preto.
    for index, original in enumerate((0x26, 0x36), FIRST + 8):

        def leaf(x, y):
            pixel = art[32 * original + 4 * y + x // 2] >> (4 * (x % 2)) & 15
            return pixel or 13

        tile(index, leaf)
    packed = lz77(art)
    if len(packed) > 0x3000 or any(rom[ART : ART + len(packed)]):
        raise ValueError("Reserva de arte ocupada")
    rom[ART : ART + len(packed)] = packed
    assert unpack_tiles(rom, ART) == art
    for addr in PRIMARY:
        assert pointer(rom, addr + 4) == 0x1169F64
        pack_into("<I", rom, addr + 4, 0x08000000 + ART)
        blocks = pointer(rom, addr + 12)
        attrs = pointer(rom, addr + 16)

        def block(idx):
            return unpack_from("<8H", rom, blocks + 16 * idx)

        def put(idx, ground, overlay):
            p = blocks + 16 * idx
            if any(rom[p : p + 16]) or any(rom[attrs + 4 * idx : attrs + 4 * idx + 4]):
                raise ValueError(hex(idx))
            pack_into("<8H", rom, p, *ground, *overlay)

        ground = block(1)[:4]
        sea = block(0x12B)[:4]
        diag = tuple(0x1000 + FIRST + i for i in range(4))
        put(0x232, sea, diag)
        put(0x233, sea, tuple(diag[i ^ 1] ^ 1024 for i in range(4)))
        rim = block(0x133)
        put(
            0x236,
            (sea[0], rim[1], 0x1400 + FIRST + 4, rim[3]),
            (0x1400 + FIRST, *block(14)[5:]),
        )
        put(0x239, sea, (0, 0, 0, 0x1400 + FIRST))
        put(0x23A, (rim[0], 0x1000 + FIRST + 7, *rim[2:4]), [0] * 4)
        put(
            0x23B,
            (sea[0], 0x1400 + FIRST + 4, sea[2], ground[3]),
            (0x1000 + FIRST + 5, 0, 0x1000 + FIRST + 6, 0),
        )
        put(0x23C, block(0x236)[:4], (0x1400 + FIRST, 0, 0, 0))
        put(0x23D, block(0x23A)[:4], block(14)[4:])
        for idx, body, crown in ((0x23E, 0x1E, 15), (0x23F, 0x1F, 14)):
            # Conservar os bits de espelhamento das metades direita/esquerda.
            lower = [
                (t & ~1023) | {0x26: FIRST + 8, 0x36: FIRST + 9}.get(t & 1023, t & 1023)
                for t in block(body)[4:]
            ]
            put(idx, lower, block(crown)[4:])
        put(0x237, (0x1400 + FIRST + 4, *ground[1:]), block(14)[4:])
        put(0x238, (0x1400 + FIRST + 4, *ground[1:]), block(15)[4:])
        for idx, top in ((0x234, 0), (0x235, 0xF)):
            put(
                idx,
                (ground[0], 0x1000 + FIRST + 4, *ground[2:]),
                block(top)[4:] if top else [0] * 4,
            )
    # Os dois bancos compartilham os atributos. O canto em (27,73)
    # mantém *todos* os atributos de água, inclusive animação e Surf.
    if pointer(rom, PRIMARY[0] + 16) != attrs:
        raise ValueError("Tabela de atributos divergente")
    rom[attrs + 4 * 0x239 : attrs + 4 * 0x23A] = rom[
        attrs + 4 * 0x12B : attrs + 4 * 0x12C
    ]
    return bytes(rom)


def forest(game):
    desc, b, *_ = game.layout(1837)
    if game.lids[96, 12] != 1837 or (desc["width"], desc["height"]) != (76, 80):
        raise ValueError("O layout da Rota 97 mudou")
    old = [list(unpack_from("<76H", b, 152 * j)) for j in range(80)]
    a = [r[:] for r in old]
    preview["forest"](a)
    a[72][5] = 0x63B
    a[71][5] = 0x1639
    for x, y in ((14, 71), (15, 72), (16, 73), (17, 74), (32, 73), (33, 74)):
        a[y][x] = 0x1632 if x >= 32 else 0x632
        a[y + 1][x] = 0x635 if x in (15, 17, 33) else 0x634
    # Conservar a árvore isolada (29,73). A primeira nova copa fica
    # atrás das duas da frente, a segunda começa em (32,75).
    a[73][27:32] = [0x1239, 0x63C, 0x62B, 0x62C, 0x533]
    a[74][26:29] = [0x633, 0x63D, 0x40F]
    a[74][31] = 0x401
    a[75][26:29] = [0x637, 0x63E, 0x63F]
    a[75][32:34] = [0x40E, 0x635]
    a[76][32:34] = [0x41E, 0x41F]
    a[77][32:34] = [0x414, 0x415]
    a[78][32:34] = [0x41C, 0x41D]
    a[75][34] = 0x1529
    a[76][34] = 0x52A
    a[73][5] = 0x638
    a[71][6] = 0x636
    rows = [
        (x, y, t, u)
        for y, (r, q) in enumerate(zip(old, a))
        for x, (t, u) in enumerate(zip(r, q))
        if t != u
    ]
    for x, y, t, u in rows:
        if (
            (t ^ u) & 0xFC00
            or 18 <= x <= 25
            or (not t & 0xC00 and (x, y, t, u) != (27, 73, 0x112B, 0x1239))
        ):
            raise ValueError(f"Surf, colisão ou altura alterados em {(x, y)}")
    return rows
