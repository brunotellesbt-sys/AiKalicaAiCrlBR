"""Circuit Town. Peças de 8×8 no banco local, sem paleta ou animação adicional."""

from struct import pack

# Índices da paleta 3 de Kanto. 0 é transparente na camada de cima.
# As metades espelhadas dividem o mesmo desenho na VRAM.
CHIPS = {
    "painel": (
        "22222222",
        "6bbbbbbc",
        "6cddcdde",
        "6dddedde",
        "6eeeeeee",
        "6dddedde",
        "6dddedde",
        "77777777",
    ),
    "quina": (
        "00000000",
        "00000000",
        "00007777",
        "00071222",
        "00712222",
        "07122222",
        "71225555",
        "7225aaaa",
    ),
    "topo": (
        "00000000",
        "00000000",
        "77777777",
        "22222222",
        "22222222",
        "22222222",
        "55555555",
        "aaaaaaaa",
    ),
    "moldura": (
        "7225abbb",
        "7225bccc",
        "7225cddd",
        "7225dddd",
        "7225eeee",
        "7225eeee",
        "72257777",
        "72222222",
    ),
    "vidro": (
        "bbbabbbb",
        "cccbcccc",
        "dddcdddd",
        "dddcdddd",
        "eeedeeee",
        "eeedeeee",
        "77777777",
        "22222222",
    ),
    "viga": (
        "72222222",
        "73333333",
        "74444444",
        "07777777",
        "07445666",
        "07224777",
        "072247cc",
        "072247bb",
    ),
    "faixa": (
        "22222222",
        "33333333",
        "44444444",
        "77777777",
        "66666666",
        "77777777",
        "cccccccc",
        "bbbbbbbb",
    ),
    "coluna": (
        "072247aa",
        "072247aa",
        "07224777",
        "07224333",
        "07224222",
        "07334222",
        "07445444",
        "07777777",
    ),
    "janela": (
        "aaaaaaaa",
        "aaaaaaaa",
        "77777777",
        "33333333",
        "22222222",
        "22222222",
        "44444444",
        "77777777",
    ),
    "monitor": (
        "77777777",
        "71111111",
        "71222222",
        "72777777",
        "727aeeee",
        "727ae111",
        "727ae1a1",
        "727ae111",
    ),
    "direita": (
        "77777777",
        "11111117",
        "22222217",
        "77777727",
        "eeeea727",
        "e111a727",
        "e1eea727",
        "e1eea727",
    ),
    "tela": (
        "727ae1ee",
        "727ae1ee",
        "727beeee",
        "72777777",
        "72222222",
        "73444444",
        "74555555",
        "75555555",
    ),
    "fim": (
        "e1eea727",
        "e111a727",
        "eeeeb727",
        "77777727",
        "22222227",
        "44444437",
        "55555547",
        "55555557",
    ),
    "teclas": (
        "71111111",
        "73272727",
        "73444444",
        "75555555",
        "74444444",
        "74333333",
        "74555555",
        "77777777",
    ),
    "persiana": (
        "72222222",
        "73333333",
        "73333333",
        "74444444",
        "77777777",
        "72222222",
        "73333333",
        "74444444",
    ),
    "base": (
        "72222222",
        "73333333",
        "73333333",
        "74444444",
        "74444444",
        "75555555",
        "76666666",
        "77777777",
    ),
    "luz": (
        "00000000",
        "00000000",
        "00000777",
        "00007111",
        "000071aa",
        "000072bb",
        "000073dd",
        "00007777",
    ),
    "poste": (
        "00000734",
        "00000734",
        "00000734",
        "00007433",
        "00007322",
        "00007444",
        "00000777",
        "00000000",
    ),
}


def graphics():
    for chip in CHIPS.values():
        if len(chip) != 8 or any(len(row) != 8 for row in chip):
            raise ValueError("Quadrante incompleto")
        raw = bytes.fromhex("".join(chip))
        yield bytes(((u & 15) << 4) | (u >> 4) for u in raw)


def draw(game):
    """Devolver a grade do passeio e os metatiles novos em ordem de gravação."""
    import struct

    _, raw, _, _ = game.layout(516)
    grid = struct.unpack("<1440H", raw)
    blocks = [game.resources[game.banks[516, k][9:]][1] for k in (0, 1)]
    made, cells = [], {}
    chips = {name: 0x3347 + i for i, name in enumerate(CHIPS)}

    def original(mid):
        return struct.unpack_from("<8H", blocks[mid // 512], mid % 512 * 16)

    def block(parts, attr=0):
        row = (pack("<8H", *parts), attr)
        if row not in made:
            made.append(row)
        return 0x328 + made.index(row)

    def overlay(base, quad, attr=0):
        return block(original(base)[:4] + quad, attr)

    def fixed(x, y, mid):
        cells[x, y] = 0x400 | mid

    def walk(x, y, mid):
        cells[x, y] = 0x3000 | mid

    # O laboratório conserva a porta e a chaminé. A pequena matriz de células
    # solares segue o caimento do telhado, entre a cumeeira e o beiral.
    solar = chips["painel"]
    for x, mid, parts in (
        (50, 0x2D1, (0xB2E4, solar, 0xB2E4, solar)),
        (51, 0x2D2, (solar, solar, solar, solar)),
        (52, 0x2D3, (solar, 0x230C, solar, 0x231C)),
    ):
        fixed(x, 2, overlay(mid, parts))

    # Quiosque de quatro casas de largura, com painel de rede sobre o PC.
    # Acesso pelo sul. A última árvore de duas colunas fica inteira à direita.
    fixed(47, 2, 0x1E)
    fixed(47, 3, 0x26)

    def band(edge, middle, side):
        center = chips[middle]
        if side == 0:
            return chips[edge], center
        if side == 3:
            return center, chips[edge] ^ 0x400
        return center, center

    for side in range(4):
        x = 43 + side
        roof = band("quina", "topo", side) + band("moldura", "vidro", side)
        panes = band("moldura", "vidro", side)
        shade = band("viga", "faixa", side)
        glass = band("coluna", "janela", side)
        bottom = (chips["base"], chips["base"] ^ 0x400)
        shutter = (chips["persiana"], chips["persiana"] ^ 0x400)
        fixed(x, 1, overlay(0x2C8, roof))
        fixed(x, 2, overlay(8, panes + shade))
        if x == 45:
            fixed(x, 3, overlay(8, glass + (chips["monitor"], chips["direita"])))
            keyboard = chips["teclas"]
            fixed(
                x,
                4,
                overlay(
                    8,
                    (chips["tela"], chips["fim"], keyboard, keyboard ^ 0x400),
                    0x20000083,
                ),
            )
        else:
            fixed(x, 3, overlay(8, glass + shutter))
            if x in (43, 46):
                fixed(x, 4, overlay(8, (0x322D, 0x322E) + bottom))
            else:
                fixed(x, 4, overlay(8, shutter + bottom))

    # Caminho de pedra já usado na entrada de Bill. Conservar as fileiras
    # livres junto aos dois lagos e as saídas dos dois edifícios.
    north = {44: 0x162, 45: 0x16B, 50: 0x16B, 51: 0x16B, 52: 0x16B, 60: 0x164}
    south = {44: 0x172, 59: 0x16B, 60: 0x16C}
    for x in range(44, 61):
        walk(x, 6, north.get(x, 0x163))
        walk(x, 7, south.get(x, 0x173))
    narrow = block((0x5220, 0x5223, 0x5210, 0x5213) + (0,) * 4)
    walk(45, 5, narrow)
    # A água termina em x=59. Usar só a coluna de terra até o deque.
    walk(59, 8, 0x172)
    walk(60, 8, 0x16C)
    walk(60, 9, narrow)
    walk(60, 10, 0x16A)
    walk(60, 11, 0x172)

    light, stem = chips["luz"], chips["poste"]
    lamp = overlay(8, (light, light ^ 0x400, stem, stem ^ 0x400), 0x20000000)
    for x, y in [(47, 5), (55, 5), (58, 8), (44, 8)]:
        fixed(x, y, lamp)
    walk(43, 5, 4)
    for x, y in [(46, 5), (56, 5), (60, 5), (43, 8), (45, 8), (57, 8)]:
        walk(x, y, 4)
    return [
        (x, y, grid[y * 72 + x], value)
        for (x, y), value in cells.items()
        if value != grid[y * 72 + x]
    ], made
