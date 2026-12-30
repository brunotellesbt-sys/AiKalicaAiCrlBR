"""Uma única orla para a Rota 14, Sea080, Coast26 e Sea085."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copytree
from struct import iter_unpack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / s) for s in ("porymap", "hoenn")]
from campanha import Campaign

lake = run_path(str(HERE.parent / "gen1-4-mata-lago/montar.py"))
common = lake["common"]
DIRECTORY = lake["DIRECTORY"]
ROUTE, WEST, COAST, EAST = (37, 32), (90, 80), (90, 89), (90, 85)
# Origens relativas ao canto noroeste da Rota 14.
ORIGINS = {ROUTE: (0, 0), WEST: (19, 59), COAST: (21, 60), EAST: (25, 60)}
# Após o Continue dos portos, antes do leitor das divisas de Surf.
START, END = 0x479700, 0x479A00
PATH = "data/layouts/J505/map.bin"
BASE = HERE.parent / "gen1-4-reencontro-unico/manifest.json"


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def edits():
    # x=16 em diante. As pontas das copas passam por cima do gramado.
    # As duas fileiras de água junto à ponta mantêm o limite a pé.
    rows = {
        56: ([0x3001] * 2, [0x3013, 0x3013]),
        57: ([0x40E, 0x40F] * 3, [0x422] * 2 + [0x405, 0x404, 0x405, 0x405]),
        58: (
            [0x41E, 0x41F] * 3 + [0x112A],
            [0x423] * 2 + [0x522, 0x523, 0x523, 0x523, 0x1131],
        ),
        59: (
            [0x424, 0x425] * 3 + [0x112A],
            [0x522, 0x523, 0x531, 0x52B, 0x52B, 0x643, 0x112B],
        ),
    }
    return [
        (x, y, a, b)
        for y, (old, new) in rows.items()
        for x, (a, b) in enumerate(zip(old, new, strict=True), 16)
    ]


def rectangles(points):
    """Juntar trechos iguais. Os índices do fundo são locais ao mapa da câmera."""
    active = {}
    for y in sorted({y for x, y in points}):
        xs = sorted(x for x, row in points if row == y)
        while xs:
            x = u = xs.pop(0)
            mid = points[x, y]
            while xs and xs[0] == u + 1 and points[xs[0], y] == mid:
                u = xs.pop(0)
            key = (x, u, mid)
            if key in active and active[key][1] != y - 1:
                yield x, u, *active.pop(key), mid
            active[key] = (active.get(key, (y, y))[0], y)
    for (x, u, mid), (y, v) in active.items():
        yield x, u, y, v, mid


def pictures(game):
    """J505 é a fonte da mata e das duas curvas, inclusive nas diagonais."""
    world = {}
    for key, (dx, dy) in ORIGINS.items():
        desc, raw, *_ = game.layout(game.lids[key])
        assert desc["primary_tileset"] == "gTileset_P10B81E0"
        for y, row in enumerate(iter_unpack(f"<{desc['width']}H", raw)):
            for x, v in enumerate(row):
                world[x + dx, y + dy] = v & 1023
    # O par de Surf coincide só com água, nunca com troncos.
    assert world[19, 59] == world[20, 59] == 0x12B
    # A borda virtual continua até a primeira coluna da faixa oeste.
    for x in range(1, 19):
        world[x, 60] = 0x123 if x < 16 else 0x131 if x == 16 else 0x243
        world[x, 61] = 0x243 if x <= 16 else 0x12B
    for key, (dx, dy) in ORIGINS.items():
        desc = game.layout(game.lids[key])[0]
        w, h = desc["width"], desc["height"]
        points = {}
        for y in range(-7, h + 8):
            for x in range(-7, w + 8):
                # A consulta só ocorre fora do mapa ou no sentinela 0x3ff.
                if 0 <= x < w and 0 <= y < h:
                    continue
                u, v = x + dx, y + dy
                if key == ROUTE and (u < 16 or v < 60):
                    continue
                if key == COAST and v < 60 and u < 24:
                    continue  # cópia real da Rota 14
                if u > 28 or v > 67:
                    continue
                points[x, y] = world.get((u, v), 0x12B)
        yield key, list(rectangles(points))

    # O fundo só é consultado depois da grade real e das conexões.
    # Não repetir o border.bin inteiro no oceano. J717 serve aos dois cais.
    assert game.lids[36, 58] == game.lids[36, 59] == 717
    assert game.lids[36, 56] == 744
    yield (
        (36, 56),
        [
            (-1, -1, 0, 29, 0x243),
            (0, 28, -1, -1, 0x243),
            (0, 28, 30, 30, 0x243),
            (-7, 37, -7, 37, 0x12B),
        ],
    )
    west = (-1, -1, 0, 12, 0x243)
    south = (0, 16, 13, 13, 0x243)
    sea = (-7, 24, -7, 20, 0x12B)
    # Em Birth, Coast01 está à direita a partir de y=4.
    yield (36, 58), [(0, 5, -1, -1, 0x243), west, south, (17, 24, 3, 3, 0x243), sea]
    yield (95, 11), [(-7, -1, 9, 9, 0x243)]
    # Em Navel, a passagem fica ao norte. A coluna de pedras de Coast11
    # continua até a areia e o recife de oeste encontra o canto do cais.
    yield (
        (36, 59),
        [
            (-7, -2, 0, 0, 0x243),
            west,
            south,
            (17, 17, 5, 12, 0x243),
            (7, 7, -7, -1, 0x243),
            sea,
        ],
    )


def separate_ports(game, raw):
    """Usar as conexões como chave apenas em Birth. Preservar J717 compartilhado."""

    def connections(key):
        return unpack_from("<I", game.data, game.headers[key] + 12)[0]

    birth = connections((36, 58))
    assert birth and [k for k in game.headers if connections(k) == birth] == [(36, 58)]
    assert birth - 0x08000000 not in game.layouts.values()
    start = DIRECTORY - 0xA0
    assert raw[start + 16 : start + 18] == bytes.fromhex("0968")
    assert not any(raw[start + 0x84 : DIRECTORY])
    # Thumb no espaço livre de fundo.s (#360), r1 aponta p/ gMapHeader.
    # b +0x84. Só r0 e r2 são temporários, ambos recarregados logo a seguir.
    pack_into("<H", raw, start + 16, 0xE038)
    pack_into(
        "<8HI",
        raw,
        start + 0x84,
        0x68CA,  # ldr r2,[r1,#12]
        0x4803,  # ldr r0,[pc,#12]  (ponteiro em +0x94)
        0x4290,  # cmp r0,r2
        0xD000,  # beq +0x8e
        0x680A,  # ldr r2,[r1]  (layout original)
        0x0011,  # movs r1,r2
        0xE7BF,  # b +0x12  (adr r0,layouts)
        0,
        birth,
    )
    return birth


def project(data):
    game = Campaign(data)
    raw = bytearray(data)
    # O leitor do #360 já aceita novos layouts até a sentinela nula.
    # Reaproveitar o espaço da projeção antiga de Sea080 para guardar os
    # seis padrões 2x2 que a extensão do índice desloca. Não mudar os pixels.
    n = len(lake["coast"]["BANDS"])
    entries = {}
    for i in range(n):
        p = DIRECTORY + 8 * i
        addr, _, _ = unpack_from("<IHH", data, p)
        entries[addr] = p

    birth = separate_ports(game, raw)

    def layout(key):
        if key == (36, 58):
            return birth
        return 0x08000000 + game.layouts[game.lids[key]]

    first = DIRECTORY + 8 * n
    assert data[first : first + 4] == bytes(4)
    target, room = unpack_from("<HH", data, entries[layout(WEST)] + 4)
    art = first + 4 - DIRECTORY
    extra = (COAST, EAST, (36, 56), (36, 58), (36, 59), (95, 11))
    moved = 8 * len(extra)
    assert room >= moved and not any(data[START:END])
    raw[DIRECTORY + target : DIRECTORY + target + moved] = data[
        first + 4 : first + 4 + moved
    ]
    for p in entries.values():
        off, size = unpack_from("<HH", data, p + 4)
        for i in range(DIRECTORY + off, DIRECTORY + off + size, 6):
            ref = unpack_from("<H", data, i + 4)[0]
            if art <= ref < art + moved:
                pack_into("<H", raw, i + 4, target + ref - art)
    for i, key in enumerate(extra):
        assert layout(key) not in entries
        entries[layout(key)] = first + 8 * i
    raw[first + moved : first + moved + 4] = bytes(4)
    cursor = START
    for key, stamps in pictures(game):
        if key == ROUTE:
            # Conservar também o acabamento do extremo oeste da rota.
            stamps.extend(
                (*bounds, ref & 0x7FFF) if ref & 0x8000 else (*bounds, -ref)
                for bounds, ref, _ in lake["bands"](game, ROUTE)
            )
        print(key, len(stamps))
        if cursor + 6 * len(stamps) > END:
            raise ValueError(f"Faixas ultrapassam a reserva em {key}")
        pack_into(
            "<IHH",
            raw,
            entries[layout(key)],
            layout(key),
            cursor - DIRECTORY,
            6 * len(stamps),
        )
        for a, b, c, d, tile in stamps:
            ref = -tile if tile < 0 else 0x8000 | tile
            pack_into("<4BH", raw, cursor, a + 7, b + 7, c + 7, d + 7, ref)
            cursor += 6
    print(hex(cursor))
    return bytes(raw)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    previous = json.loads(BASE.read_bytes())
    pair = migrar.pair(base)
    for ed, data in pair.items():
        if sha256(data).hexdigest() != previous[ed]["rom_sha256"]:
            raise ValueError("Usar o par do reencontro único do #366")
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / p for p in ("base", "editor", "final")]
        migrar.export(before, pair)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        copytree(before, editor)
        game = Campaign(pair["Normal"])
        common["edit"](editor, game.lids[ROUTE], game.names[ROUTE], edits())
        paths = {PATH}
        if set(migrar.differences(before, editor)) != paths:
            raise ValueError("Alteração fora da Rota 14")
        final = {ed: project(patch(data, editor, paths)) for ed, data in pair.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, pair, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
