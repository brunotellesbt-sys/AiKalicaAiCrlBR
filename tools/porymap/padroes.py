"""Triagem local de padrões de terreno da Gen 1–4. Não altera blocos."""

from collections import defaultdict
from dataclasses import dataclass

# Endereços dos bancos nativos da campanha, antes da divisão 512/512 do editor.
KANTO = 0x10B81E0
PALLET = 0x10B8168
KANTO_SEA = 0x10B8960
# Banco secundário e peça do canto inferior direito das casas de barco.
# Os vãos de Slateport, Rota 104 e Sootopolis têm outros fundos legítimos.
PORT_CORNERS = {
    PALLET: 0x2F9,
    0x10B8180: 0x3F1,
    0x10B8228: 0x3B1,
    0x10B8210: 0x327,
    0x10B81F8: 0x380,
    0x10B88A0: 0x3F1,
    0x10B8900: 0x318,
    0x10B8150: 0x3F1,
    0x4E6584: 0x297,
}
HOENN = 0x10B9050
METEOR = 0x10B8FA8
VERMILION = 0x10B8138
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
GRASS = {8, 9, 16, 17, 0xE7}
DRY_GRASS = {0x3000 | t for t in GRASS}
ROCK_K = (0x1CB, 0x1CC, 0x1D3, 0x1D4)
ROCK_H = (0x348, 0x349, 0x350, 0x351)


@dataclass(frozen=True)
class Grid:
    width: int
    height: int
    cells: tuple
    primary: int
    secondary: int
    frlg: bool

    def __post_init__(self):
        if (
            min(self.width, self.height) <= 0
            or len(self.cells) != self.width * self.height
        ):
            raise ValueError("Dimensões incompatíveis com a grade")

    def word(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.cells[y * self.width + x]

    def tile(self, x, y):
        value = self.word(x, y)
        return None if value is None else value & 1023

    def area(self, rect):
        left, top, right, bottom = rect
        if not (0 <= left <= right < self.width and 0 <= top <= bottom < self.height):
            raise ValueError("Retângulo fora do mapa ou invertido")
        return ((x, y) for y in range(top, bottom + 1) for x in range(left, right + 1))


# Código, fonte, diagnóstico e conferência sugerida. Nenhum alerta autoriza reparo automático.
RULES = {
    "rodape": (
        317,
        "Faixa no rodapé do porto",
        "O fundo à direita da fachada muda entre a parede e a base. Compare a sombra, a areia ou a madeira nas duas peças de fundo.",
    ),
    "ponte": (
        320,
        "Encaixe interrompido na ponte",
        "Água bloqueada interrompe a borda de madeira sob o piso contínuo. Preserve a colisão sob o barco ao conferir o encaixe.",
    ),
    "pedra": (
        322,
        "Meia pedra na encosta",
        "A metade direita junto à encosta tem mar liso à esquerda. A metade sobre água e a variante com espuma são encaixes válidos.",
    ),
    "saida": (
        312,
        "Faixa de Surf interrompida",
        "O trecho declarado como mar comum tem colisão, outra altura ou outro comportamento. Reveja também o extremo na outra câmera e a conexão do mapa.",
    ),
    "rocha": (
        234,
        "Rocha incompleta",
        "Confira os quatro quadrantes e a orientação da pedra. Preserve a altura e a colisão de cada casa.",
    ),
    "divisa": (
        234,
        "Objeto na divisa",
        "A grade termina dentro do objeto. Compare o vizinho nas duas câmeras antes de decidir se falta uma peça.",
    ),
    "margem": (
        234,
        "Grama cortada pelo mar",
        "Há grama diretamente contra água lisa. Confira a transição da costa e os cantos.",
    ),
    "altura": (
        234,
        "Saída de nível zero",
        "Piso livre de altura zero encosta em água de altura 1. Teste o desembarque e a volta sem caminhar sobre o mar.",
    ),
    "tablado": (
        289,
        "Ponte no piso do cais",
        "O bloco de ponte tem altura 15. Confira se permite Surf sob o deque diante da porta.",
    ),
    "pilha": (
        299,
        "Parede de pedrinhas",
        "Há um quadrado 2×2 de recife. Confira se o limite deveria ter uma única fileira com mar atrás.",
    ),
    "espuma": (
        303,
        "Espuma virada para a areia",
        "Há uma curva de mar no quadrante interno. Confira o canto côncavo, a orientação do tile e o verso da praia.",
    ),
    "moita": (
        303,
        "Grama alta junto ao mar",
        "Falta a faixa seca ao redor do encontro terrestre. Confira também as diagonais.",
    ),
    "curva": (
        308,
        "Descontinuidade no recife",
        "A linha pula água já bloqueada. Confira se o contorno deve acompanhar a curva sem ocupar a faixa de Surf.",
    ),
    "passagem": (
        308,
        "Pedra sem bloqueio",
        "O recife aparece em uma casa livre. Verifique o comportamento e teste o choque dos dois lados.",
    ),
    "copa": (
        308,
        "Copa com fundo de terra no mar",
        "A primeira fileira da mata usa o fundo de grama de frente para o mar. Confira o acabamento das duas metades.",
    ),
    "areia": (
        308,
        "Mancha isolada na areia",
        "O detalhe de grama ocupa quatro peças cercadas por praia. Confira se o detalhe deveria continuar até a vegetação.",
    ),
    "flutuante": (
        310,
        "Copa sem margem",
        "Duas metades da copa usam o próprio mar como fundo. Confira o barranco entre a água e os troncos.",
    ),
    "tronco": (
        311,
        "Árvore sem a fileira intermediária",
        "O cume vai direto para outra copa. Compare o miolo e a base das duas metades no banco ativo.",
    ),
    "desembarque": (
        None,
        "Margem com água bloqueada",
        "Água de borda com colisão separa mar livre de grama acessível. Teste desembarque e volta com A. Preserve barreiras intencionais e barcos.",
    ),
    "ponta": (
        314,
        "Cais interrompido",
        "A continuação do piso entre as duas laterais do cais termina em água bloqueada. Confira se a estrutura deveria continuar até o limite do mapa.",
    ),
    "farol": (
        308,
        "Recife afastado do farol",
        "Há água livre junto à base do farol. Confira se a barreira termina ao lado dele e se o terminal fica acessível.",
    ),
}


def square(x, y):
    return [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]


def reef_gaps(grid, x, y, reef, sea):
    """Procurar uma lacuna somente no fundo bloqueado entre duas pedras."""
    blocked = 0x1400 | sea
    for dx, dy in DIRS:
        if grid.tile(x + dx, y + dy) != reef:
            continue
        if grid.tile(x - dx, y - dy) == reef:
            yield (x, y)
        for a, b in ((-dy, dx), (dy, -dx)):
            # Não atravessar um canto já fechado pelo lado oposto.
            if grid.tile(x + dx + a, y + dy + b) == reef:
                continue
            if grid.tile(x + a, y + b) == reef:
                yield (x, y)
            elif (
                grid.word(x + a, y + b) == blocked
                and grid.tile(x + 2 * a, y + 2 * b) == reef
                and grid.tile(x + dx + 2 * a, y + dy + 2 * b) != reef
            ):
                yield (x, y)
                yield (x + a, y + b)


def wave_inside(grid, x, y, words):
    # No banco Kanto os quatro quadrantes do piso usam flips próprios.
    # No canto côncavo só há água pela diagonal. 0x1AC é o canto externo.
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        if words[i] != (0x4DAC, 0x49AC, 0x45AC, 0x41AC)[i]:
            continue
        a, b = grid.word(x + dx, y), grid.word(x, y + dy)
        if (
            a is not None
            and b is not None
            and a >> 12 == b >> 12 == 3
            and grid.word(x + dx, y + dy) == 0x112B
        ):
            return True
    return False


def broken_deck(grid, x, y):
    """Distinguir falhas de uma ou duas casas de uma ponta ou boca de Surf."""
    for left, right in ((1, 1), (1, 2), (2, 1)):
        if (grid.tile(x - left, y), grid.tile(x + right, y)) != (0x1CE, 0x1CE):
            continue
        if all(
            grid.word(i, y) == 0x152B for i in range(x - left + 1, x + right)
        ) and all(grid.tile(i, y - 1) == 0x1C6 for i in range(x - left, x + right + 1)):
            return True
    return False


def check(grid, rect, artwork=None):
    """Só abrir ocorrências dentro do recorte. Usar até duas casas de contexto."""
    hits = defaultdict(set)
    flags = set()
    tile, word = grid.tile, grid.word
    kanto = grid.frlg and grid.primary == KANTO
    coastal = grid.frlg and grid.primary in (KANTO, KANTO_SEA)
    corner = (
        PORT_CORNERS.get(grid.secondary) if coastal and artwork is not None else None
    )
    hoenn = not grid.frlg and grid.primary == HOENN
    rocks = ROCK_K if kanto else ROCK_H if hoenn and grid.secondary == METEOR else ()
    reef, sea = (0x243, 0x12B) if kanto else (0x1F9, 0x170)
    for x, y in grid.area(rect):
        m = tile(x, y)
        p = x, y
        if m in rocks:
            i = rocks.index(m)
            origin = (x - i % 2, y - i // 2)
            pieces = square(*origin)
            actual = tuple(tile(*q) for q in pieces)
            if None in actual:
                hits["divisa"].add(p)
            elif actual != rocks:
                hits["rocha"].update(pieces)
        if corner is not None and m == corner and tile(x, y - 1) == m - 3:
            if artwork.words(m)[1:4:2] != artwork.words(m - 3)[1:4:2]:
                hits["rodape"].add(p)
        if coastal and m in (0x113, 0x11B):
            top = y - int(m == 0x11B)
            if (tile(x, top), tile(x, top + 1)) == (0x113, 0x11B) and all(
                tile(x - 1, row) in (0x12B, 0x1D9) for row in (top, top + 1)
            ):
                hits["pedra"].add(p)
        if coastal and word(x, y) == 0x152B and broken_deck(grid, x, y):
            hits["ponte"].add(p)
        if not (kanto or hoenn):
            continue
        if m == reef:
            if not word(x, y) & 0xC00:
                hits["passagem"].add(p)
            for dx, dy in ((0, 0), (-1, 0), (0, -1), (-1, -1)):
                cells = square(x + dx, y + dy)
                if all(tile(*q) == reef for q in cells):
                    hits["pilha"].update(cells)
        if word(x, y) == (0x1400 | sea):
            hits["curva"].update(reef_gaps(grid, x, y, reef, sea))
        if not kanto:
            continue
        if m in GRASS:
            for dx, dy in DIRS:
                q = x + dx, y + dy
                if tile(*q) == sea:
                    hits["margem"].add(p)
                if word(x, y) == m and word(*q) in range(0x1128, 0x112E):
                    hits["altura"].add(p)
        if (
            artwork is not None
            and word(x, y) >> 12 == 3
            and artwork.attr(m) & 0x1FF in (0x17, 0x21)
            and wave_inside(grid, x, y, artwork.words(m))
        ):
            hits["espuma"].add(p)
        if word(x, y) == 0x300D and any(
            word(x + i, y + j) == 0x112B for i in (-1, 0, 1) for j in (-1, 0, 1)
        ):
            hits["moita"].add(p)
        if grid.secondary == PALLET and word(x, y) == 0xF305:
            hits["tablado"].add(p)
        if grid.secondary == VERMILION and word(x, y) == 0x112B:
            west = (tile(x + 1, y), tile(x + 1, y + 1)) == (0x297, 0x29F)
            east = (tile(x - 1, y), tile(x - 1, y + 1)) == (0x28E, 0x2AF)
            if west or east:
                hits["farol"].add(p)
        if (
            grid.secondary == VERMILION
            and m == 0x1C1
            and tuple(word(i, y) for i in range(x - 2, x + 3))
            == (
                0x152C,
                0x302,
                0x5C1,
                0x303,
                0x152A,
            )
            and all(word(i, y + 1) == 0x152B for i in range(x - 2, x + 3))
        ):
            hits["ponta"].add(p)
        if word(x, y) in range(0x1520, 0x1531) and m != sea:
            # Uma quina pode tocar a grama só na diagonal (Ilha 2).
            near = [word(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            if 0x112B in near and any(v in DRY_GRASS for v in near):
                hits["desembarque"].add(p)
        if m in (0x10A, 0x10B, 0xE, 0xF):
            a = x - (m & 1)
            pair = (tile(a, y), tile(a + 1, y))
            if (tile(a, y + 1), tile(a + 1, y + 1)) == (0x14, 0x15):
                if pair == (0x10A, 0x10B) and all(
                    tile(i, y - 1) in (sea, reef) for i in (a, a + 1)
                ):
                    hits["flutuante"].update([(a, y), (a + 1, y)])
                if pair == (0xE, 0xF):
                    hits["tronco"].update([(a, y), (a + 1, y)])
                    if all(tile(i, y - 1) in (sea, reef) for i in (a, a + 1)):
                        hits["copa"].update([(a, y), (a + 1, y)])

        grass_patch = (0x1EB, 0x1EA, 0x1E9, 0x1E8)
        if m in grass_patch:
            i = grass_patch.index(m)
            a, b = x - i % 2, y - i // 2
            cells = square(a, b)
            if tuple(tile(*q) for q in cells) == grass_patch and all(
                tile(u + dx, v + dy) in range(0x10C, 0x127)
                for u, v in cells
                for dx, dy in DIRS
                if (u + dx, v + dy) not in cells
            ):
                hits["areia"].update(cells)
    if corner is not None:
        flags.add("rodape")
    if coastal:
        flags.update(("ponte", "pedra"))
    if kanto or hoenn:
        flags.update(("pilha", "curva", "passagem"))
    if rocks:
        flags.update(("rocha", "divisa"))
    if kanto:
        flags.update(
            (
                "flutuante",
                "tronco",
                "desembarque",
                "copa",
                "areia",
                "margem",
                "altura",
                "moita",
            )
        )
        if artwork is not None:
            flags.add("espuma")
        if grid.secondary == PALLET:
            flags.add("tablado")
        if grid.secondary == VERMILION:
            flags.update(("ponta", "farol"))
    # A leitura pode usar o entorno. Os resultados nunca saem do recorte.
    left, top, right, bottom = rect
    result = {}
    for code, cells in hits.items():
        contained = {
            (x, y) for x, y in cells if left <= x <= right and top <= y <= bottom
        }
        if contained:
            result[code] = contained
    return result, sorted(flags)


def example(grid, rect, bank_id, label, source, physical=False):
    """Carimbo local para uma reclamação nova. Nunca casar o mesmo ID em outro banco."""
    if not label.strip() or not source.strip():
        raise ValueError("Informe motivo e origem do exemplo")
    x, y, right, bottom = rect
    w, h = right - x + 1, bottom - y + 1
    if not (1 <= w <= 16 and 1 <= h <= 16 and w * h >= 2):
        raise ValueError("Use de 2 a 256 casas, com no máximo 16 por lado")
    mask = 65535 if physical else 1023
    return {
        "versao": 1,
        "banco": bank_id,
        "motivo": label,
        "origem": source,
        "largura": w,
        "altura": h,
        "fisico": physical,
        "blocos": [grid.word(*p) & mask for p in grid.area(rect)],
    }


def matches(grid, rect, bank_id, stamp):
    if (
        not isinstance(stamp, dict)
        or stamp.get("versao") != 1
        or type(stamp.get("fisico")) is not bool
    ):
        raise ValueError("Formato do exemplo inválido")
    if stamp.get("banco") != bank_id:
        raise ValueError("O exemplo pertence a outros bancos, gráficos ou paletas")
    w, h, tiles = (stamp.get(k) for k in ("largura", "altura", "blocos"))
    mask = 65535 if stamp["fisico"] else 1023
    if (
        not all(type(i) is int and 1 <= i <= 16 for i in (w, h))
        or w * h < 2
        or not isinstance(tiles, list)
        or len(tiles) != w * h
        or any(type(i) is not int or i < 0 or i > mask for i in tiles)
        or not all(
            isinstance(stamp.get(k), str) and stamp[k].strip()
            for k in ("motivo", "origem")
        )
    ):
        raise ValueError("Exemplo incompleto ou fora dos limites")
    result = set()
    _, _, right, bottom = rect
    for x, y in grid.area(rect):
        if (
            x + w - 1 > right
            or y + h - 1 > bottom
            or grid.word(x, y) & mask != tiles[0]
        ):
            continue
        area = (x, y, x + w - 1, y + h - 1)
        if all(
            grid.word(*p) & mask == m
            for p, m in zip(grid.area(area), tiles, strict=True)
        ):
            result.update(grid.area(area))
    return result
