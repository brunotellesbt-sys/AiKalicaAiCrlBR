"""Praias do Atlas. Aplicar no par do #302, com o Porymap 6.3.1."""

from collections import defaultdict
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
beach = HERE.parent / "gen1-4-praias"
CODE, TABLE, LIMIT = 0x478180, 0x478580, 0x47B000
BLOCKS, ATTRS = 0x10D0240, 0x10CFC54
SEA, SAND, GRASS = 0x112B, 0x3115, 0x300D
ALT = (0x10FEA54, 0x10FE454)

# Cada linha de grama começa em x e tem n casas. O resto da antiga
# mancha volta a ser areia. Manter um anel para caminhar e desembarcar.
PATCHES = {
    (90, 60): (10, [(27, 2), (26, 3), (25, 4), (26, 3)]),
    (90, 62): (10, [(22, 2), (22, 3), (23, 2)]),
    (90, 64): (16, [(15, 1), (14, 3), (14, 3), (14, 2)]),
    (90, 66): (11, [(15, 2), (15, 3), (15, 4), (15, 2), (15, 2)]),
    (92, 50): (11, [(12, 4), (11, 6), (13, 2)]),
    (94, 10): (26, [(14, 3), (14, 5), (15, 3)]),
    (94, 11): (12, [(23, 3), (23, 4), (23, 3)]),
}
# As duas ilhas maiores tinham o mesmo retângulo de vegetação até
# a água. Contornar a enseada com areia e manter clareiras diferentes.
GROVES = {
    (92, 32): [(22, [(12, 2), (11, 4), (11, 5), (12, 4)])],
    (92, 52): [
        (12, [(20, 4), (18, 6), (17, 7), (16, 7), (16, 6),
              (16, 5), (16, 4), (15, 4), (15, 5), (16, 3)]),
        (16, [(26, 3), (24, 6), (23, 8), (23, 7), (24, 4)]),
    ],
    (93, 21): [
        (14, [(15, 2), (14, 4), (13, 6), (13, 7),
              (14, 7), (13, 6), (12, 5), (13, 3)]),
        (12, [(19, 3), (19, 4), (20, 3), (21, 3), (22, 5),
              (23, 6), (23, 6), (22, 5), (22, 3)]),
    ],
}
# Pontas onde o canto de fora entrava na areia ou a espuma não fechava.
TIPS = {(91, 32), (91, 63), (91, 75), (91, 77), (93, 20),
        (93, 22), (93, 34), (93, 39)}
NORTH = {(x, y) for y, xs in [(15, range(14, 17)), (16, range(13, 18)),
                               (17, (13, 14, 17))] for x in xs}
CORNERS = ((-1, -1), (1, -1), (-1, 1), (1, 1))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def shore(i, horizontal, vertical, diagonal):
    # Os quatro quadrantes são NO, NE, SO, SE. A espuma do canto
    # côncavo (1ad) não tem a curva azul do canto externo (1ac).
    if horizontal and vertical:
        return (0x4DAC, 0x49AC, 0x45AC, 0x41AC)[i]
    if horizontal:
        return 0x41AB if i % 2 else 0x4DAA
    if vertical:
        return 0x41A9 if i >= 2 else 0x4DA8
    if diagonal:
        return (0x4DAD, 0x49AD, 0x45AD, 0x41AD)[i]
    return (0x5020, 0x5021, 0x5021, 0x5020)[i]


def verge(i, horizontal, vertical, diagonal, original):
    # Usar os recortes nativos areia/relva da paleta 5. Só a metade
    # da célula voltada para a moita recebe relva baixa.
    flip = 0x400 * i
    if horizontal and vertical:
        return 0x5004 ^ flip
    if horizontal:
        return 0x5014 ^ (flip & 0x400)
    if vertical:
        return 0x5005 ^ (flip & 0x800)
    if diagonal:
        return 0x5411 ^ flip
    return original


def plan(game):
    from campanha import EVENTS, terrain, pointer

    blocks, entries = {}, {}
    for key in sorted(PATCHES.keys() | GROVES.keys() | TIPS):
        lid = game.lids[key]
        special = key == (91, 32)
        banks = ALT if special else (BLOCKS, ATTRS)
        secondary = pointer(game.data, game.layouts[lid] + 20)
        if game.limits[lid][0] != 640 or tuple(pointer(game.data, secondary + i) for i in (12, 16)) != banks:
            raise ValueError(f"Banco inesperado em {key}")
        w, h, data, *_ = terrain(game.data, game.layouts[lid])
        grid = {(i % w, i // w): v for i, v in enumerate(unpack_from(f"<{w*h}H", data))}
        new = grid.copy()
        if key == (90, 64):
            for p in NORTH:
                assert grid[p] == SEA
                new[p] = SAND
        if key in PATCHES or key in GROVES:
            islands = GROVES[key] if key in GROVES else [PATCHES[key]]
            patch = {(x, y) for start, rows in islands
                     for y, (first, n) in enumerate(rows, start)
                     for x in range(first, first + n)}
            events = game.map(key)
            assert all((e["x"], e["y"]) not in patch | (NORTH if key == (90, 64) else set())
                       for typ in EVENTS for e in events[typ])
            for p in new:
                if p in patch:
                    assert new[p] in (SAND, GRASS) or key == (90, 64)
                    x, y = p
                    if any(new[x + dx, y + dy] >> 12 == 1
                           for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                        raise ValueError(f"Grama junto à água em {key} {p}")
                    new[p] = GRASS
                elif new[p] == GRASS:
                    new[p] = SAND
        changes = []
        for (x, y), raw in new.items():
            old = grid[x, y]
            mid = raw & 1023
            if raw >> 12 != 3:
                continue
            if raw != GRASS:
                if not (0x10C <= mid <= 0x126 or 0x3CA <= mid <= 0x3E1):
                    continue
                bank = game.resources[game.banks[lid, mid >= 512][9:]]
                orig = unpack_from("<8H", bank[1], 16 * (mid % 512))
                attr = unpack_from("<I", bank[2], 4 * (mid % 512))[0]
                words = list(orig)
                for i, (dx, dy) in enumerate(CORNERS):
                    around = (new[x + dx, y], new[x, y + dy], new[x + dx, y + dy])
                    if key == (90, 64) or (old == GRASS and raw == SAND) or raw in (0x33D7, 0x33D8, 0x33DB, 0x33DC,
                                                 0x33DD, 0x33DF, 0x33E1):
                        words[i] = shore(i, *(a >> 12 == 1 for a in around))
                    if words[i] in (0x5020, 0x5021):
                        words[i] = verge(i, *(a == GRASS for a in around), words[i])
                if tuple(words) != orig:
                    token = (banks, tuple(words), attr)
                    if raw == 0x33D7:
                        raw = 0x33D0
                    else:
                        first = 0x35A if special else 0x2E1
                        n = sum(b == banks for b, *_ in blocks)
                        raw = (raw & 0xFC00) | blocks.setdefault(token, first + n)
            if raw != old:
                changes.append((x, y, old, raw))
        if changes:
            entries["%d.%d" % key] = changes
    # Verificar todos os layouts que apontam para os dois bancos, inclusive bordas.
    reserved = {(b, mid) for (b, _, _), mid in blocks.items()}
    for lid in set(game.lids.values()):
        layout = game.layouts[lid]
        secondary = pointer(game.data, layout + 20)
        bank = tuple(pointer(game.data, secondary + i) for i in (12, 16))
        if bank in (ALT, (BLOCKS, ATTRS)):
            _, _, cells, edge, *_ = terrain(game.data, layout)
            if any((bank, v & 1023) in reserved for v in unpack_from(f"<{(len(cells)+len(edge))//2}H", cells + edge)):
                raise ValueError(f"Bloco já referenciado em J{lid}")
    return blocks, entries


def prepare(raw, blocks):
    # O banco secundário é compartilhado. Só ocupar blocos vazios e sem referências.
    buf = bytearray(raw)
    for ((base, flags), words, attr), mid in blocks.items():
        b, a = base + 16 * (mid - 640), flags + 4 * (mid - 640)
        if mid >= 0x3CA or any(raw[b:b + 16]) or any(raw[a:a + 4]):
            raise ValueError(f"Metatile ocupado {mid:#x}")
        pack_into("<8H", buf, b, *words)
        pack_into("<I", buf, a, attr)
    return bytes(buf)


def groups(data):
    pos = 0
    while data[pos:pos + 2] != b"\xff\xff":
        g, m, n = unpack_from("<BBH", data, pos)
        pos += 4
        yield (g, m), [unpack_from("<bbHH", data, pos + i * 6) for i in range(n)]
        pos += 6 * n


def update(raw, code, edits):
    # O leitor do Continue para no primeiro grupo do mapa. Unir as duas
    # gerações em ordem, inclusive quando a grama volta a ser areia.
    maps = defaultdict(list)
    for table in (raw[TABLE:LIMIT], edits):
        for key, rows in groups(table):
            maps[key].extend(rows)
    merged = bytearray()
    for key, rows in maps.items():
        merged += pack("<BBH", *key, len(rows))
        for row in rows:
            merged += pack("<bbHH", *row)
    merged += b"\xff\xff"
    if len(code) > TABLE - CODE or len(merged) > LIMIT - TABLE or any(raw[0x478A00:LIMIT]):
        raise ValueError("Espaço do Continue indisponível")
    out = bytearray(raw)
    out[CODE:TABLE] = code.ljust(TABLE - CODE, b"\0")
    out[TABLE:TABLE + len(merged)] = merged
    return bytes(out)


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-ilhotas/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != ref[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Usar o par do #302")
    game = Campaign(source["Normal"])
    blocks, entries = plan(game)
    if plan(Campaign(source["Hard"])) != (blocks, entries):
        raise ValueError("Terreno divergente entre as edições")
    prepared = {ed: prepare(raw, blocks) for ed, raw in source.items()}
    code = run_path(str(beach / "hooks.py"))["compile_hook"](TABLE, 0x478080, HERE / "continuar.c")
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / x for x in ("antes", "editor", "depois")]
        migrar.export(before, prepared)
        shutil.copytree(before, editor)
        changes = set()
        for label, rows in entries.items():
            key = tuple(map(int, label.split(".")))
            lid = game.lids[key]
            common["edit"](editor, lid, game.names[key], rows)
            changes.add(f"data/layouts/J{lid}/map.bin")
        if migrar.differences(before, editor) != changes:
            raise ValueError("Grade inesperada")
        table = run_path(str(beach / "montar.py"))["tables"](entries, editor)
        final = {ed: update(patch(raw, editor, changes), code, table) for ed, raw in prepared.items()}
        migrar.export(after, final)
        if migrar.differences(after, editor):
            raise ValueError("Releitura divergente")
        migrar.save_pair(out, source, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
