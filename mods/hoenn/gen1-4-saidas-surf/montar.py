"""Passagens do Atlas sobre as duas edições do #311."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / p) for p in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
START, END = 0x51A400, 0x51B000
ROM = 0x08000000
# Ponto de referência, origem, sentido, destino, primeira faixa em cada mapa e largura.
# O deslocamento é a diferença entre as duas faixas. A volta usa o inverso.
PASSAGES = [
    ("four", (37, 15), "down", (92, 24), 9, 1, 6),
    ("kindle", (37, 45), "right", (95, 34), 122, 1, 4),
    ("two", (37, 13), "down", (90, 25), 8, 8, 5),
    ("three", (37, 49), "down", (95, 47), 2, 1, 6),
    ("birth", (36, 56), "right", (95, 10), 5, 0, 5),
    ("fuchsia", (37, 37), "left", (91, 35), 20, 1, 4),
    ("pallet", (37, 39), "left", (95, 41), 25, 1, 5),
    ("slateport", (0, 24), "right", (95, 99), 34, 1, 6),
    ("pacifidlog-oeste", (0, 47), "down", (94, 48), 59, 26, 5),
    ("pacifidlog-leste", (0, 46), "down", (95, 96), 26, 10, 6),
    ("mirage", (0, 45), "down", (94, 59), 27, 16, 6),
    ("rota-124", (0, 39), "left", (95, 82), 63, 1, 6),
    ("rota-125", (0, 40), "up", (95, 79), 9, 12, 6),
    ("rota-128", (0, 43), "up", (95, 93), 96, 1, 6),
    ("rota-129", (0, 44), "right", (94, 25), 11, 7, 6),
    ("ever-grande", (0, 8), "right", (94, 17), 71, 2, 6),
]
INVERSE = {"up": "down", "down": "up", "left": "right", "right": "left"}


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def links():
    out = defaultdict(dict)
    for _, k, d, j, i, t, _ in PASSAGES:
        out[k][j] = (d, i - t)
        out[j][k] = (INVERSE[d], t - i)
    # Manter a metade leste da falésia visível na câmera da Rota 54.
    out[37, 13][95, 36] = ("down", 24)
    out[95, 36][37, 13] = ("up", -24)
    return out


def prepare(data):
    from campanha import Campaign
    from mapa import pointer

    game = Campaign(data)
    result = bytearray(data)
    here = game.layouts[633]
    dst = 0x51E200
    if any(result[dst : dst + 48 * 24 * 2]) or unpack_from("<II", data, here) != (
        48,
        20,
    ):
        raise ValueError("Reserva ou tamanho de Two Island diferente")
    src = pointer(data, here + 12)
    result[dst : dst + 48 * 24 * 2] = data[src : src + 48 * 20 * 2] + pack(
        "<H", 0x112B
    ) * (48 * 4)
    pack_into("<I", result, here + 4, 24)
    pack_into("<I", result, here + 12, ROM + dst)
    # As duas faixas de mar só usam água e recife primários, mas a
    # câmera precisa do banco de Two Island para os cantos 0x3DC–0x3E0.
    for k in [(90, 25), (95, 36)]:
        layout = game.layouts[game.lids[k]]
        if any(v not in (0x112B, 0x1643) for row in grid(game, k) for v in row):
            raise ValueError(k)
        result[layout + 16 : layout + 24] = data[here + 16 : here + 24]
    return bytes(result)


def grid(game, key):
    from mapa import terrain

    w, h, raw, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return [list(unpack_from(f"<{w}H", raw, 2 * w * i)) for i in range(h)]


def plan(game):
    game = type(game)(prepare(game.data))
    original = {k: grid(game, k) for k in set(links()) | {(0, 15)}}
    changes = defaultdict(dict)

    def put(k, x, y, stone=False):
        val = original[k][y][x]
        emerald = game.banks[game.lids[k], 0] == "gTileset_P10B9050"
        sea, reef = (0x1170, 0x15F9) if emerald else (0x112B, 0x1643)
        if val not in (
            reef,
            sea,
            sea | 0x400,
            0x0643,
            0x3170,
            0x1276,
            0x166F,
            0x1273,
            0x0575,
            0x0576,
            0x057D,
            0x057E,
        ):
            raise ValueError((k, x, y, hex(val)))
        changes[k][x, y] = reef if stone else sea

    def line(k, y, a, b):
        for x in range(a, b + 1):
            put(k, x, y, True)

    def col(k, x, a, b):
        for y in range(a, b + 1):
            put(k, x, y, True)

    # Four Island. Manter o cais, os dois barcos e o bloco inteiro de gelo.
    four = (37, 15)
    col(four, 0, 27, 29)
    col(four, 0, 36, 39)
    line(four, 39, 1, 8)
    put(four, 32, 39, True)
    # Trechos sem conexão na mesma margem ficam com uma única fileira.
    # Manter os três patamares de J633 dentro da grade. A conexão
    # substitui a borda repetida a partir da primeira linha do vizinho.
    two = (37, 13)
    border = run_path(str(HERE.parent / "gen1-4-encosta/grade.py"))["coast"]()
    for y in range(20, 24):
        put(two, 0, y, True)
        for x in range(16, 48):
            mid = border[y * 64 + x]
            if mid != 0x12B:
                changes[two][x, y] = 0x400 | mid
            elif x >= 38:
                changes[two][x, y] = 0x152B
    # Fechar as pontas orientais onde termina a faixa vista da Rota 54.
    for y, edge in [
        (20, [0x47D, 0x475, 0x472]),
        (21, [0x47C, 0x47D, 0x472]),
        (22, [0x7DD, 0x7DD, 0x7DE]),
    ]:
        for x, tile in enumerate(edge + [0x152B] * 5, 40):
            changes[two][x, y] = tile
    changes[two][40, 19] = 0x475
    changes[two][41, 19] = 0x475
    changes[two][42, 19] = 0x4B2
    for x in range(43, 48):
        changes[two][x, 19] = 0x7DD
    put((90, 25), 0, 0, True)
    col((95, 34), 0, 0, 7)

    col((36, 56), 29, 0, 29)
    col((0, 8), 39, 69, 70)
    col((0, 8), 39, 78, 79)
    col((0, 44), 79, 0, 3)
    col((0, 44), 79, 19, 38)
    line((0, 43), 0, 80, 119)

    # As rochas no extremo sul de Pacifidlog têm de terminar com uma
    # face sobre o mar mesmo quando vistas a partir das rotas laterais.
    def foot(k, start, old, tiles):
        if original[k][39][start : start + len(old)] != old or len(tiles) != len(old):
            raise ValueError(k)
        for x, tile in enumerate(tiles, start):
            changes[k][x, 39] = tile

    foot(
        (0, 47),
        67,
        [0x572, 0x573, 0x473, 0x473, 0x471, 0x473] + [0x471] * 7,
        [0x1570, 0x1570, 0x582] + [0x479] * 10,
    )
    foot((0, 15), 0, [0x471] * 20, [0x479] * 20)
    foot((0, 46), 0, [0x471] * 16 + [0x475, 0x574], [0x479] * 16 + [0x584, 0x1170])
    # O recife da faixa do Atlas já serve de limite. Evitar fileiras duplas
    # e água com colisão invisível em frente à saída.
    for x in range(11, 43):
        if x not in (37, 38):
            put((0, 45), x, 38)
            put((0, 45), x, 39)
    for x in range(18):
        put((0, 40), x, 0)
        put((0, 40), x, 1)
    for y in range(62, 71):
        put((0, 39), 0, y)
        put((0, 39), 1, y)
    for y in range(33, 56):
        put((0, 24), 38, y)
        put((0, 24), 39, y)
    # Alinhar as laterais com os limites do canal.
    line((92, 24), 0, 0, 7)
    line((94, 48), 0, 24, 31)
    line((95, 96), 0, 0, 15)
    line((94, 59), 0, 0, 31)
    col((95, 10), 0, 0, 5)
    put((95, 41), 7, 0, True)
    put((95, 79), 0, 7, True)
    put((95, 99), 0, 0, True)
    # A Rota 132 tem uma pedra 2x2 na boca. A abertura engloba os quatro blocos.
    double = {(0, 47), (0, 45), (0, 39), (0, 40), (37, 37), (37, 39), (37, 45), (0, 24)}
    for tag, k, d, j, i, t, width in PASSAGES:
        for key, side, start in [(k, d, i), (j, INVERSE[d], t)]:
            h, w = len(original[key]), len(original[key][0])
            for u in range(start, start + width):
                for depth in range(1 + int(key in double)):
                    x, y = {
                        "up": (u, depth),
                        "down": (u, h - 1 - depth),
                        "left": (depth, u),
                        "right": (w - 1 - depth, u),
                    }[side]
                    put(key, x, y)
    return {
        k: [
            (x, y, original[k][y][x], v)
            for (x, y), v in sorted(m.items(), key=lambda t: t[0][::-1])
            if v != original[k][y][x]
        ]
        for k, m in changes.items()
    }


def records(game):
    for k, edges in links().items():
        row = game.map(k)
        items = row["connections"] or []
        for target, (direction, offset) in edges.items():
            ident = game.ids[target]
            if any(e["map"] == ident for e in items):
                raise ValueError((k, ident))
            items.append(dict(direction=direction, offset=offset, map=ident))
        yield k, items


def edit(folder, game, entries):
    extra = 0
    for k, items in records(game):
        path = folder / "data/maps" / game.names[k] / "map.json"
        row = json.loads(path.read_bytes())
        extra += len(items) - len(row["connections"] or [])
        row["connections"] = items
        path.write_text(json.dumps(row, indent=2) + "\n")
    path = folder / "journey/origem.json"
    info = json.loads(path.read_bytes())
    info["totais"]["connections"] += extra
    path.write_text(json.dumps(info, indent=2) + "\n")
    for key, rows in entries.items():
        if rows:
            common["edit"](folder, game.lids[key], game.names[key], rows)


def refresh_view(rom, entries, game, source=0x51EF00):
    # Reaproveita o leitor de Continue do #308 e as linhas já instaladas.
    # A janela de câmera inclui sete casas dos mapas vizinhos.
    pointer = 0x51EE24
    table = 0x520000
    if unpack_from("<I", rom, pointer)[0] != ROM + source:
        raise ValueError("Tabela de câmera diferente")
    extra = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"](
        entries, game
    )
    pairs = {}
    maps = defaultdict(bytearray)

    def append(src, pos):
        (n,) = unpack_from("<H", src, pos)
        pos += 2
        indexes = []
        for _ in range(n):
            pair = unpack_from("<HH", src, pos)
            indexes.append(pairs.setdefault(pair, len(pairs)))
            pos += 4
        while True:
            (key,) = unpack_from("<H", src, pos)
            if key == 0xFFFF:
                return pos + 2
            (size,) = unpack_from("<H", src, pos + 2)
            pos += 4
            for _ in range(size):
                x, y, i = unpack_from("<BBB", src, pos)
                maps[key].extend((x, y, indexes[i]))
                pos += 3
            pos += size % 2

    old_end = append(rom, source)
    append(extra, 0)
    out = bytearray(pack("<H", len(pairs)))
    for pair in pairs:
        out += pack("<HH", *pair)
    for key, stream in maps.items():
        out += pack("<HH", key, len(stream) // 3) + stream + bytes(len(stream) % 2)
    out += b"\xff\xff"
    # A partir do #312 a tabela já ocupa o destino. Só a extensão precisa estar livre.
    free = old_end if source == table else table
    if not free <= table + len(out) <= 0x522000 or any(rom[free : table + len(out)]):
        raise ValueError("Sem espaço na reserva de câmera")
    rom[table : table + len(out)] = out
    pack_into("<I", rom, pointer, ROM + table)


def patch(data, entries, folder=None):
    from campanha import Campaign, DIRECTIONS
    from mapa import pointer

    data = prepare(data)
    game = Campaign(data)
    rom = bytearray(data)
    if any(data[START:END]):
        raise ValueError("Reserva ocupada")
    for key, rows in entries.items():
        lid = game.lids[key]
        if list(game.lids.values()).count(lid) != 1:
            raise ValueError(key)
        layout = game.layouts[lid]
        pos = pointer(data, layout + 12)
        w, h = unpack_from("<II", data, layout)
        for x, y, old, new in rows:
            addr = pos + 2 * (y * w + x)
            if unpack_from("<H", data, addr)[0] != old:
                raise ValueError((key, x, y))
            pack_into("<H", rom, addr, new)
        if (
            folder
            and rom[pos : pos + 2 * w * h]
            != (folder / f"data/layouts/J{lid}/map.bin").read_bytes()
        ):
            raise ValueError(key)
    cursor = START
    ids = {v: k for k, v in game.ids.items()}
    for k, items in records(game):
        block = pack("<II", len(items), ROM + cursor + 8)
        for e in items:
            block += pack(
                "<IiBBxx", DIRECTIONS.index(e["direction"]), e["offset"], *ids[e["map"]]
            )
        pack_into("<I", rom, game.headers[k] + 12, ROM + cursor)
        rom[cursor : cursor + len(block)] = block
        cursor += len(block)
    # Os dois bancos FRLG compartilham os gráficos primários. Aplicar o
    # adaptador do #310 só às novas divisas que mudam entre esses bancos.
    call = common["call"]
    previous = 0x51FF80
    if data[0x1A6F50:0x1A6F54] != call(previous, 0x1A6F50):
        raise ValueError("Adaptador diferente")
    for tag, k, d, j, *_ in [*PASSAGES, ("sea26", (95, 36), "down", (90, 31))]:
        a, b = [int(game.banks[game.lids[p], 0].split("_P")[-1], 16) for p in (k, j)]
        if a == b:
            continue
        if {a, b} != {0x10B81E0, 0x10B8960} or data[a : a + 12] != data[b : b + 12]:
            raise ValueError(tag)
        code = data[0x516158:0x516178] + pack(
            "<5I",
            *(
                ROM + v
                for v in (
                    game.layouts[game.lids[k]],
                    b,
                    game.layouts[game.lids[j]],
                    a,
                    previous + 1,
                )
            ),
        )
        rom[cursor : cursor + len(code)] = code
        previous = cursor
        cursor += len(code)
    if cursor > END:
        raise ValueError(hex(cursor))
    rom[0x1A6F50:0x1A6F54] = call(previous, 0x1A6F50)
    refresh_view(rom, entries, Campaign(bytes(rom)))
    return bytes(rom)


def build(base, out):
    import migrar
    from campanha import Campaign

    raw = migrar.pair(base)
    prior = json.loads(
        (HERE.parent / "gen1-4-encostas-mata/manifest.json").read_bytes()
    )
    for e, rom in raw.items():
        if sha256(rom).hexdigest() != prior[e]["rom_sha256"]:
            raise ValueError(e)
    with TemporaryDirectory() as tmp:
        ref, folder, final = [Path(tmp) / p for p in ("base", "editor", "final")]
        migrar.export(ref, raw)
        archive = base / migrar.ARCHIVE.name
        migrar.check_archive(ref, archive)
        with ZipFile(archive) as z:
            z.extractall(folder)
        game = Campaign(raw["Normal"])
        entries = plan(game)
        expanded = Campaign(prepare(raw["Normal"]))
        path = folder / "data/layouts/layouts.json"
        table = json.loads(path.read_bytes())
        for lid in (633, 1146, 1147):
            info, base_grid, *_ = expanded.layout(lid)
            index = next(
                i for i, item in enumerate(table["layouts"]) if item["id"] == info["id"]
            )
            table["layouts"][index] = info
            (folder / info["blockdata_filepath"]).write_bytes(base_grid)
        path.write_text(json.dumps(table, indent=2) + "\n")
        edit(folder, expanded, entries)
        changes = migrar.differences(ref, folder)
        result = {ed: patch(rom, entries, folder) for ed, rom in raw.items()}
        migrar.export(final, result)
        if migrar.differences(final, folder):
            raise ValueError(migrar.differences(final, folder))
        migrar.save_pair(out, raw, result, changes, final)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
