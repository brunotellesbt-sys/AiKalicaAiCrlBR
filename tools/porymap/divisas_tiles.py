"""Comparar um recorte com o banco e o enquadramento de uma segunda câmera."""

from collections import defaultdict
from dataclasses import dataclass
from struct import unpack_from

from padroes import DIRS, Grid, KANTO, KANTO_SEA

RULES = {
    "orla": (
        316,
        "Mar sem contorno na borda externa",
        "A água livre encosta em uma borda de mar sem mapa vizinho. Confira se o filtro de borda desenha as pedras no limite declarado.",
    ),
    "prolongamento": (
        316,
        "Recife ausente na câmera do canal",
        "A abertura termina numa pedra, mas falta o prolongamento externo na tabela do canal. A marca fica na água adjacente do mapa largo. Confira o filtro de borda no jogo.",
    ),
    "barco": (
        320,
        "Barco coberto na divisa",
        "O centro do barco entra na grade de outra conexão da câmera. Confira o deslocamento da costa e a posição do barco ao cruzar.",
    ),
    "banco": (
        322,
        "Bloco fora do banco vizinho",
        "O ID do bloco ultrapassa o banco disponível na outra câmera. Compare o prédio e o deque dos dois lados da divisa.",
    ),
    "paleta": (
        323,
        "Água muda de paleta",
        "O mesmo desenho de água usa outra paleta e produz pixels diferentes no banco vizinho. Compare a faixa nas duas fases das ondas.",
    ),
}

# Centro das duas embarcações de Five Island. Não confundir com os clones.
BOATS = {"OBJ_EVENT_GFX_344", "OBJ_EVENT_GFX_565"}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}


@dataclass(frozen=True)
class Link:
    key: tuple
    direction: str
    offset: int
    width: int
    height: int

    def origin(self, w, h):
        return {
            "up": (self.offset, -self.height),
            "down": (self.offset, h),
            "left": (-self.width, self.offset),
            "right": (w, self.offset),
        }[self.direction]


@dataclass(frozen=True)
class View:
    key: tuple
    grid: Grid
    art: object
    links: tuple
    border: bytes
    boats: tuple

    def covering(self, x, y):
        for link in self.links:
            u, v = link.origin(self.grid.width, self.grid.height)
            if u <= x < u + link.width and v <= y < v + link.height:
                yield link.key


def relative(a, b):
    """Origem de b no sistema de coordenadas de a. Rejeitar conexões ambíguas."""
    links = [link for link in a.links if link.key == b.key]
    reverse = [link for link in b.links if link.key == a.key]
    if len(links) != 1 or len(reverse) != 1:
        raise ValueError(f"Conexão ausente ou ambígua entre {a.key} e {b.key}")
    link, back = links[0], reverse[0]
    if back.direction != OPPOSITE[link.direction] or back.offset != -link.offset:
        raise ValueError(f"Conexão sem volta simétrica entre {a.key} e {b.key}")
    return link.origin(a.grid.width, a.grid.height)


def projections(data, key):
    """Tabela da Gen 1–4 do #316. As coordenadas na ROM têm margem de sete casas."""
    start, end = 0x479B00, 0x47A400
    (count,) = unpack_from("<I", data, start)
    if start + 4 + count * 4 > end:
        raise ValueError("Tabela de prolongamentos fora da reserva")
    result = set()
    for i in range(count):
        y, x, number, group = unpack_from("<4B", data, start + 4 + i * 4)
        if (group, number) == key:
            result.add((x - 7, y - 7))
    return result


def open_rim(view, rect):
    """Somente os limites declarados que não pertencem a uma conexão."""
    grid = view.grid
    if not grid.frlg or grid.primary not in (KANTO, KANTO_SEA):
        raise ValueError(
            "O limite declarado requer um banco costeiro de Kanto ou Sevii"
        )
    if not (
        rect[0] == 0
        or rect[1] == 0
        or rect[2] == grid.width - 1
        or rect[3] == grid.height - 1
    ):
        raise ValueError("O recorte do limite deve alcançar uma borda da grade")
    rim = {
        word & 1023 for word in unpack_from(f"<{len(view.border) // 2}H", view.border)
    }
    if not rim or not rim <= {0x1D9, 0x12B}:
        return set()
    return {
        (x, y)
        for x, y in grid.area(rect)
        if grid.word(x, y) in (0x112B, 0x11D9)
        and any(
            grid.word(x + dx, y + dy) is None and not any(view.covering(x + dx, y + dy))
            for dx, dy in DIRS
        )
    }


def reef_tail(source, camera, x, y, u, v, extended):
    """O recife virtual fica uma casa além da grade de origem, fora do canal."""
    a, b = source.grid, camera.grid
    if a.word(x, y) != 0x112B or not (
        a.primary == b.primary == KANTO_SEA
        and source.border
        and source.border == b"\x43\x16" * (len(source.border) // 2)
        and camera.border == source.border
    ):
        return False
    # (u,v) é a posição desta casa na câmera estreita. Testar somente as
    # extensões laterais da primeira ou última fileira, sem tapar a passagem.
    side = next(link.direction for link in camera.links if link.key == source.key)
    if side in ("up", "down") and v in (-1, b.height) and not 0 <= u < b.width:
        dx, dy = 0, 1 if v == -1 else -1
    elif side in ("left", "right") and u in (-1, b.width) and not 0 <= v < b.height:
        dx, dy = 1 if u == -1 else -1, 0
    else:
        return False
    if a.word(x + dx, y + dy) is not None:
        return False
    tx, ty = u + dx, v + dy
    corner = min(max(tx, 0), b.width - 1), min(max(ty, 0), b.height - 1)
    return (
        b.word(*corner) == 0x1643
        and (tx, ty) not in extended
        and not any(source.covering(x + dx, y + dy))
        and not any(camera.covering(tx, ty))
    )


def water_shift(a, b, mid):
    if (
        mid not in (0x12B, 0x1D9)
        or a.attr(mid) & 511 != 0x15
        or b.attr(mid) & 511 != 0x15
    ):
        return False
    before, after = a.words(mid), b.words(mid)
    return (
        before != after
        and all(x & 0xFFF == y & 0xFFF for x, y in zip(before, after, strict=True))
        and a.image(mid).tobytes() != b.image(mid).tobytes()
    )


def compare(source, camera, rect, extended, via=None):
    """Só sinalizar casas no recorte e dentro do alcance da câmera indicada."""
    if via is None:
        dx, dy = relative(camera, source)
    else:
        x1, y1 = relative(camera, via)
        x2, y2 = relative(via, source)
        dx, dy = x1 + x2, y1 + y2
    a, b = source.grid, camera.grid
    grids = (a, b, via.grid) if via else (a, b)
    if not all(g.frlg and g.primary in (KANTO, KANTO_SEA) for g in grids):
        raise ValueError(
            "A comparação de câmeras requer bancos costeiros de Kanto ou Sevii"
        )
    active = ["banco", "barco", "paleta"]
    if via is None and a.primary == b.primary == KANTO_SEA:
        active.append("prolongamento")
    hits = defaultdict(set)
    visible, hidden, differences, shifts = 0, [], {}, {}
    for x, y in a.area(rect):
        u, v = x + dx, y + dy
        if not (-7 <= u < b.width + 7 and -5 <= v < b.height + 5):
            continue
        p = x, y
        visible += 1
        mid = a.tile(x, y)
        covered = [k for k in camera.covering(u, v) if k != source.key]
        if covered or b.word(u, v) is not None:
            hidden.append(p)
            if p in source.boats:
                hits["barco"].add(p)
            # A câmera lê a grade física, não os blocos da ilha projetada.
            continue
        if "prolongamento" in active and reef_tail(
            source, camera, x, y, u, v, extended
        ):
            hits["prolongamento"].add(p)
        if not camera.art.contains(mid):
            hits["banco"].add(p)
        else:
            if mid not in shifts:
                shifts[mid] = water_shift(source.art, camera.art, mid)
            if shifts[mid]:
                hits["paleta"].add(p)
                differences[mid] = [
                    art.words(mid)[0] >> 12 for art in (source.art, camera.art)
                ]
    if not visible:
        raise ValueError("Recorte fora do alcance da câmera indicada")
    return (
        hits,
        active,
        dict(
            mapa=".".join(map(str, camera.key)),
            via=".".join(map(str, via.key)) if via else None,
            deslocamento=(dx, dy),
            alcance=visible,
            tamanho=(b.width, b.height),
            sobrepostas=hidden,
            assinatura=camera.art.identity,
            paletas=differences,
            limites=camera.art.limits,
        ),
    )
