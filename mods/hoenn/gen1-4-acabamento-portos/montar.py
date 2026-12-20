"""Acabamento das casas de barco e margens de Sevii sobre o par do #318."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import shutil
from struct import pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / p) for p in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
PORT, PATH, CANYON = (37, 18), (37, 56), (37, 59)
WATER, ROCK = 0x112B, 0x1643
ROM = 0x08000000


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def grid(game, key):
    from mapa import terrain
    w, h, body, *_ = terrain(game.data, game.layouts[game.lids[key]])
    return w, h, unpack_from(f"<{w*h}H", body)


def changes(game):
    result = {}
    for key in (PORT, PATH, CANYON):
        w, h, tiles = grid(game, key)
        edits = {}

        def row(y, x, *words):
            assert 0 <= y < h and 0 <= x <= w - len(words)
            for i, word in enumerate(words, x):
                edits[i, y] = word

        if key == PORT:
            row(28, 21, 0x4B3, 0x471, 0x471)
            row(29, 13, WATER, WATER, 0x1278, *([0x126B] * 4), 0x1269, 0x473, 0x471, 0x471)
            row(30, 0, *([ROCK] * 13))
            for y, x in enumerate([12, 11, 11, 10, 10, 10, 11, 11, 12, 13], 30):
                row(y, x, ROCK)
            row(39, 13, *([ROCK] * 11))
            for y in range(30, 35):
                row(y, 20, 0x1274, 0x473, 0x471, 0x471)
            row(35, 20, 0x1274, 0x47B, 0x47C, 0x47C)
            row(36, 20, 0x1278, 0x126B, 0x126B, 0x126B)
            row(34, 13, 0x5CB, 0x5CC)
            row(35, 13, 0x5D3, 0x5D4)
        elif key == PATH:
            row(75, 0, *([0x47C] * 5), 0x47D, 0x48A)
            row(76, 0, *([0x126B] * 5), 0x1279, 0x48A)
            for y in range(77, 80):
                row(y, 0, *([WATER] * 7), 0xF370, 0xF371, 0xF371, 0xF372, WATER, WATER)
            row(77, 11, 0x1123, 0x1123, 0x300D)
            row(78, 12, WATER)
            row(78, 18, WATER, WATER)
            row(79, 18, WATER, WATER)
            for y in (79, 80):
                row(y, 21, WATER, WATER)
        else:
            # Do cais até o penhasco, incluindo as três lacunas ao lado do iate.
            for y in (5, 6, 7):
                row(y, 23, ROCK)
            # A água ocupa a linha toda, sem uma meia encosta no bloco de Surf.
            row(8, 10, 0x3008, 0x1272, *([0x1273] * 11), ROCK)
            row(9, 10, 0x468, *([0x7FB] * 6), 0x7FC, *([0x67B] * 5), 0x67C)
            row(10, 22, 0x473)
            for y in range(10, 19):
                row(y, 23, 0x7FD)
            row(14, 22, 0x47B)
            row(19, 23, 0x7FE)
        result[key] = [(x, y, tiles[y*w+x], new) for (x, y), new in edits.items()
                       if tiles[y*w+x] != new]
    return result


# Posição do rodapé direito. Em três bancos, o mesmo desenho atende mais de um cais.
PORTS = {
    (37, 0): (21, 23), (37, 8): (10, 14), (37, 13): (8, 13), (37, 15): (8, 33),
    (37, 16): (20, 18), (37, 17): (23, 18), (37, 18): (9, 28), (37, 37): (7, 15),
    (37, 44): (67, 9), (37, 46): (28, 5), (37, 49): (10, 18),
    (76, 17): (14, 40), (96, 9): (25, 14),
}
GRID, CODE = 0x47A400, 0x47AC00


def prepare(raw, code, compiled):
    from campanha import Campaign, pointer
    game = Campaign(raw)
    buf = bytearray(raw)
    if any(raw[GRID:0x47B000]) or not 0 < len(code) <= 0x400:
        raise ValueError("Reserva indisponível")
    port = game.layouts[game.lids[PORT]]
    src = pointer(raw, port + 12)
    assert unpack_from("<II", raw, port) == (24, 30)
    buf[GRID:GRID+1920] = raw[src:src+1440] + pack("<240H", *([WATER] * 240))
    pack_into("<I", buf, port + 4, 40)
    pack_into("<I", buf, port + 12, ROM + GRID)

    def address(key, tile, offset=12):
        layout = game.layouts[game.lids[key]]
        secondary = tile >= 640
        bank = pointer(raw, layout + (20 if secondary else 16))
        return pointer(raw, bank + offset) + (tile - 640 * secondary) * (16 if offset == 12 else 4)

    # Repetir o fundo do vão logo acima, inclusive a sombra entre a parede
    # e o deque. Nas duas praias, buscar a areia adjacente. A frente fica intacta.
    edges = {}
    for key, (x, y) in PORTS.items():
        w, _, tiles = grid(game, key)
        end = address(key, tiles[y*w+x] & 1023)
        above = address(key, tiles[(y-1)*w+x] & 1023)
        if key in ((37, 8), (96, 9)):
            above = address(key, tiles[y*w+x+1] & 1023)
            for dy in (1, 2):
                wall = address(key, tiles[(y-dy)*w+x] & 1023)
                for offset in (2, 6):
                    buf[wall+offset:wall+offset+2] = raw[above+offset:above+offset+2]
        for i in (2, 6):
            bg = raw[above+i:above+i+2]
            if edges.setdefault(end+i, bg) != bg:
                raise ValueError("Fundo incompatível no banco compartilhado")
            buf[end+i:end+i+2] = bg

    def block(key, tile, top, attr, base=(0x41C6, 0x41C7, 0x41C7, 0x41C6)):
        b, a = address(key, tile), address(key, tile, 16)
        if any(raw[b:b+16] + raw[a:a+4]):
            raise ValueError((key, tile))
        pack_into("<8H", buf, b, *base, *top)
        pack_into("<I", buf, a, attr)

    for i in range(3):
        left = 0x1A50 if i == 0 else 0x1251
        right = 0x1E50 if i == 2 else 0x1252
        block(PATH, 0x370+i, (left, right, left, right), 0x70)
    # A face baixa dá lugar a um patamar alto que vira para o sul.
    block(CANYON, 0x3FB, (0x1062, 0x1063, 0x10B2, 0x10B3), 0x20000000)
    block(CANYON, 0x3FC, (0x1062, 0x1063, 0x107E, 0x107F), 0x20000000)
    block(CANYON, 0x3FD, (0x1084, 0x1085, 0x1094, 0x1095), 0x20000000)
    block(CANYON, 0x3FE, (0x1084, 0x1085, 0x1094, 0x109B), 0x20000000)
    call = common["call"]
    assert raw[0x46E036:0x46E03A] == call(0x479500, 0x46E036)
    buf[CODE:CODE+len(code)] = code
    buf[0x46E036:0x46E03A] = call(CODE, 0x46E036)
    rival["patch_rival"](buf, compiled)
    return bytes(buf)


def trainer(game):
    events = game.map(CANYON)
    (npc,) = [o for o in events["object_events"] if o["journey_local_id"] == 1]
    assert (npc["x"], npc["y"], npc["elevation"], npc["script"]) == (12, 6, 3, "JourneyScript_08385365")
    npc["x"] = 9
    return events


rival = run_path(str(HERE / "rival.py"))


def compile_code(compiled):
    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))
    return hook["compile_hook"](compiled[1]["here"] | 1, 0x479500, HERE / "continuar.c")


def coast(data):
    # Recalcular a tabela do #316. Só a câmera na ponta de Coast 30 ganha
    # três projeções externas com a nova altura de Six Island.
    from campanha import Campaign
    shores = run_path(str(HERE.parent / "gen1-4-divisas-mar/montar.py"))
    start, end = shores["TABLE"], shores["END"]
    points = shores["bands"](Campaign(data))
    def encode(rows):
        return pack("<I", len(rows)) + b"".join(
            pack("<4B", y + 7, x + 7, n, g) for (g, n), x, y in sorted(rows)
        )
    extra = {((94, 24), 7, y) for y in range(12, 15)}
    if not extra <= points or data[start:end] != encode(points-extra).ljust(end-start, b"\0"):
        raise ValueError("Projeções inesperadas na divisa")
    updated = encode(points)
    if len(updated) > end-start:
        raise ValueError("Tabela de divisas sem espaço")
    return data[:start] + updated + data[start+len(updated):]


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-dialogos-ingles/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Usar o par do #318")
    compiled = rival["compile_rival"]()
    code = compile_code(compiled)
    prepared = {ed: prepare(raw, code, compiled) for ed, raw in source.items()}
    game = Campaign(prepared["Normal"])
    rows = changes(game)
    if changes(Campaign(prepared["Hard"])) != rows:
        raise ValueError("Terreno divergente entre as edições")
    with TemporaryDirectory() as tmp:
        orig, before, editor, after = [Path(tmp) / x for x in ("base", "antes", "editor", "depois")]
        migrar.export(orig, source)
        migrar.export(before, prepared)
        shutil.copytree(before, editor)
        event = f"data/maps/{game.names[CANYON]}/map.json"
        (editor / event).write_text(json.dumps(trainer(game), indent=2, ensure_ascii=False) + "\n")
        paths = {event}
        for key, cells in rows.items():
            lid = game.lids[key]
            common["edit"](editor, lid, game.names[key], cells)
            paths.add(f"data/layouts/J{lid}/map.bin")
        if migrar.differences(before, editor) != paths:
            raise ValueError("Grade inesperada")
        final = {ed: coast(patch(raw, editor, paths)) for ed, raw in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, migrar.differences(orig, after), after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
