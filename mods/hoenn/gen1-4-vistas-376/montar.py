"""Aproximação de Seven Island e canais da Rota 12 e de Birth Harbor."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
from editar import edit
from mapa import pointer, prepare
from projeto import GRID

BASE = HERE.parent / "gen1-4-visao-surf/manifest.json"
camera = run_path(str(HERE.parent / "gen1-4-curvas-surf/montar.py"))
DIR, Campaign = camera["DIR"], camera["Campaign"]
STAMPS, BANDS, END = 0x46F778, 0x47A2A0, 0x47A400
PREVIOUS, CALL, HOOK = 0x51AB00, 0x46E036, 0x4724A0
WATER, REEF = 0x112B, 0x1643
COASTS = {1171: (6, 0x478480), 1632: (8, 0x47A500)}
LINKS = [((90, 40), (90, 53), 9), ((94, 95), (95, 11), 1), ((95, 26), (95, 11), 25)]


def install(data, edition):
    return camera["transform"](data, edition, False, HERE)


def parent(data, edition):
    return camera["transform"](data, edition, True, HERE)


def grid(game, lid):
    desc, blocks, *_ = game.layout(lid)
    return list(iter_unpack(f"<{desc['width']}H", blocks))


def margin(game):
    # Fechar o topo que, no mapa da ilha, continua até Trainer Tower.
    # A primeira fileira compartilhada pelas duas câmeras é a de índice 4.
    return [
        (0x27A, 0x27B, 0x27B, 0x27B, 0x27B, 0x27C, 0x27A),
        (0x073, 0x071, 0x071, 0x071, 0x071, 0x075, 0x072),
        (0x073, 0x071, 0x071, 0x071, 0x071, 0x075, 0x072),
        (0x07B, 0x07C, 0x07C, 0x07C, 0x07C, 0x07D, 0x072),
        *grid(game, 637)[4:14],
    ]


def views(game):
    # Sea472 (23,5) = Seven Island (0,0). A coluna zero está na grade.
    island = margin(game)
    yield (94, 72), {
        (23 + x, 5 + y): island[y][x] & 1023 for y in range(14) for x in range(1, 7)
    }


def cameras(source):
    game = Campaign(source)
    raw = bytearray(source)
    entries = list(views(game))
    first = DIR + 55 * 8
    art = first + 4
    size = len(entries) * 8
    if (
        any(source[first:art])
        or any(source[STAMPS : STAMPS + size])
        or STAMPS + size > 0x46F800
    ):
        raise ValueError("Rever a sentinela e a reserva de padrões")
    # Cada entrada nova desloca um padrão de quatro metatiles. Atualizar
    # todas as referências antigas sem mudar o valor que o leitor devolve.
    raw[STAMPS : STAMPS + size] = source[art : art + size]
    seen = set()
    for slot in range(DIR, first, 8):
        ptr, off, length = unpack_from("<IHH", source, slot)
        if not ptr or ptr in seen or length % 6:
            raise ValueError("Índice anterior inválido")
        seen.add(ptr)
        for ref in range(DIR + off + 4, DIR + off + length, 6):
            value = unpack_from("<H", source, ref)[0]
            if art <= DIR + value < art + size:
                pack_into("<H", raw, ref, value + STAMPS - art)
    cursor = BANDS
    for key, points in entries:
        lid = game.lids[key]
        ptr = 0x08000000 + game.layouts[lid]
        if ptr in seen or list(game.lids.values()).count(lid) != 1:
            raise ValueError(f"Layout compartilhado ou já tratado em {key}")
        records = b"".join(
            pack("<4BH", x + 7, u + 7, y + 7, v + 7, tile | 0x8000)
            for x, u, y, v, tile in camera["rectangles"](points)
        )
        if cursor + len(records) > END or any(source[cursor : cursor + len(records)]):
            raise ValueError("Reserva das vistas ocupada")
        raw[cursor : cursor + len(records)] = records
        pack_into("<IHH", raw, first, ptr, cursor - DIR, len(records))
        cursor += len(records)
        first += 8
    pack_into("<I", raw, first, 0)
    return bytes(raw)


def workshop(raw, layout, before, after):
    w, h = len(before[0]), len(before)
    blocks = b"".join(pack(f"<{w}H", *row) for row in before)
    changes = [
        dict(x=x, y=y, antes=before[y][x], depois=v)
        for y, row in enumerate(after)
        for x, v in enumerate(row)
        if before[y][x] != v
    ]
    with TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "original", Path(tmp) / "editado"
        # Abrir os bancos do destino com todos os metatiles necessários.
        temp = bytearray(raw)
        p = pointer(temp, layout + 12)
        temp[p : p + len(blocks)] = b"".join(pack(f"<{w}H", *row) for row in after)
        prepare(src, bytes(temp), layout)
        (src / GRID).write_bytes(blocks)
        edit(src, dst, changes)
        return (dst / GRID).read_bytes()


def change_offset(game, raw, key, target, old, new):
    conns = game.map(key)["connections"]
    (i,) = [i for i, row in enumerate(conns) if row["map"] == game.ids[target]]
    table = pointer(game.data, game.headers[key] + 12)
    p = pointer(game.data, table + 4) + i * 12 + 4
    if unpack_from("<i", raw, p)[0] != old:
        raise ValueError(f"Conexão inesperada em {key}")
    pack_into("<i", raw, p, new)


def atlas(raw):
    """O motor usa os retângulos globais até para desenhar a faixa vizinha."""
    from atlas_surf_runtime import _tables

    tables = (0x6F8E10, 0x9ED8D4, 0xAA7DC4)

    def chunks():
        p = tables[0]
        return [
            dict(group=k >> 8, number=k & 255, index=i, x=x, y=y, width=w, height=h)
            for i, (k, x, y, w, h) in enumerate(
                iter_unpack("<HhhBB", raw[p : p + 532 * 8])
            )
        ]

    original = _tables(chunks())
    for index, group, number, x, y, h in [
        (50, 90, 53, 777, 394, 6),
        (511, 95, 11, 1601, 858, 8),
    ]:
        # A tabela do marcador também contém os dois canais.
        for start in (*tables, 0x4DF478):
            p = start + index * 8
            if unpack_from("<BBhhBB", raw, p) != (number, group, x, y, 8, h):
                raise ValueError("Coordenadas do Atlas incompatíveis")
            pack_into("<hhB", raw, p + 2, x - 8, y, 16)
    adjusted = _tables(chunks())
    for start in (0x6F83AC, 0xAA7360):
        old, new = (
            pack("<644H", *table["row_chunks"]) for table in (original, adjusted)
        )
        if raw[start : start + len(old)] != old:
            raise ValueError("Índice espacial incompatível")
        raw[start : start + len(new)] = new
    if any(original[k] != adjusted[k] for k in original if k != "row_chunks"):
        raise ValueError("Rever os limites espaciais do Atlas")


def assemble(source, hook):
    game = Campaign(source)
    raw = bytearray(cameras(source))

    def reserve(address, payload):
        if any(raw[address : address + len(payload)]):
            raise ValueError(f"Reserva ocupada em {address:#x}")
        raw[address : address + len(payload)] = payload

    island, sea = margin(game), grid(game, 1593)
    if len(sea) != 14 or any(len(row) != 24 or row[-1] != REEF for row in sea):
        raise ValueError("Rever a margem de Sea472")
    p, coast = game.layouts[1593], game.layouts[1604]
    raw[p + 16 : p + 24] = source[coast + 16 : coast + 24]
    after = [list(row) for row in sea]
    for y in range(9):
        after[y + 5][23] = 0x1400 | (island[y][0] & 1023)
    start = pointer(source, p + 12)
    raw[start : start + 24 * 14 * 2] = workshop(raw, p, sea, after)

    # A metade leste conserva os acessos. O cais continua no extremo oeste.
    for lid, (h, address) in COASTS.items():
        rows = grid(game, lid)
        if len(rows) != h or any(len(r) != 8 for r in rows):
            raise ValueError(f"Rever a largura de J{lid}")
        before = [list(row) + [WATER] * 8 for row in rows]
        after = [
            [REEF if y in (0, h - 1) else WATER] * 8 + list(row)
            for y, row in enumerate(rows)
        ]
        pack_into("<I", raw, game.layouts[lid], 16)
        pack_into("<I", raw, game.layouts[lid] + 12, 0x08000000 + address)
        reserve(address, workshop(raw, game.layouts[lid], before, after))
    for key, target, old in LINKS:
        change_offset(game, raw, key, target, old, old - 8)
        change_offset(game, raw, target, key, -old, 8 - old)

    atlas(raw)
    call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
    if len(hook) > 0x472600 - HOOK or raw[CALL : CALL + 4] != call(PREVIOUS, CALL):
        raise ValueError("Rever a cadeia de Continue")
    reserve(HOOK, hook)
    raw[CALL : CALL + 4] = call(HOOK, CALL)
    return bytes(raw)


def build(base, out):
    # Desfazer a camada BPS no teste isolado de habitats não usa imagens.
    from migrar import differences, export, pair, save_pair

    expected = json.loads(BASE.read_bytes())
    original = pair(base)
    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"](
        0, PREVIOUS, HERE / "continuar.c"
    )
    final = {}
    for ed, data in original.items():
        if sha256(data).hexdigest() != expected[ed]["rom_sha256"]:
            raise ValueError(f"Usar {ed} após o #380")
        final[ed] = assemble(data, hook)
    with TemporaryDirectory() as tmp:
        before, after = Path(tmp) / "antes", Path(tmp) / "depois"
        export(before, original)
        export(after, final)
        changes = differences(before, after)
        save_pair(out, original, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
