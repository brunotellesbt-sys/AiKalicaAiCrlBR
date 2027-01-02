"""Completar a Rota 85 até o mar da 94, ao lado de Ever Grande."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign, pointer
import atlas_journey as atlas

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-ponte-vermilion/manifest.json"
NORTH, SOUTH = (93, 71), (94, 4)
SEA, REEF = 0x1170, 0x15F9
ROM, CAMERA = 0x08000000, 0x46DF70
# Continuação da área devolvida pelo #405, após as rotinas do #408.
LINKS, CODE, GRID = 0x126A290, 0x126A2E4, 0x126A400


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as tmp:
        def arm(cmd, *args):
            return check_output(["arm-none-eabi-" + cmd, *args], cwd=tmp)

        arm("as", HERE / "mar.s", "-o", "mar.o")
        for name in ("text", "camera"):
            arm("objcopy", "-O", "binary", "-j", "." + name, "mar.o", name)
        symbols = arm("nm", "-g", "mar.o").decode().splitlines()
        offsets = {k: int(a, 16) for a, _, k in map(str.split, symbols)}
        return (Path(tmp) / "text").read_bytes(), (Path(tmp) / "camera").read_bytes(), offsets


def spatial(buf):
    # O motor procura o dono de cada casa em faixas de 32 linhas.
    # A 85 agora alcança a faixa 23. Aproveitar o último u16 de alinhamento
    # antes dos intervalos, mantendo todos os índices das outras faixas.
    chunks = pointer(buf, 0x150060)
    rows = pointer(buf, 0x150140)
    ids = pointer(buf, 0x150148)
    assert chunks == pointer(buf, 0x17B174) == pointer(buf, 0x1A594C)
    assert rows == pointer(buf, 0x1A5960) and ids == pointer(buf, 0x1A5964)
    records = list(iter_unpack("<HhhBB", buf[chunks:chunks + 533 * 8]))
    idx = records.index((0x5D47, 1110, 696, 28, 34))
    assert (0x5E04, 1129, 752, 8, 8) in records
    for k, x, y, w, h in records:
        if w and h and x < 1138 and x + w > 1110 and y < 752 and y + h > 730:
            raise ValueError(f"Sobreposição com {k:04x}")
    buf[chunks + idx * 8 + 7] = 56
    start = rows + (736 // 32 - 7) * 8
    first, n, largest = unpack_from("<HHH", buf, start)
    assert (first, n, largest) == (476, 32, 47)
    assert rows - ids == 648 * 2 and buf[rows-2:rows] == b"\0\0"
    old = list(unpack_from("<647H", buf, ids))
    at = next(i for i in range(first, first + n) if records[old[i]][1] > 1110)
    old.insert(at, idx)
    pack_into("<648H", buf, ids, *old)
    pack_into("<H", buf, start + 2, n + 1)
    for p in range(start + 8, rows + 22 * 8, 8):
        pack_into("<H", buf, p, unpack_from("<H", buf, p)[0] + 1)


def chart(buf):
    for zoom in (1, 2):
        pixels = atlas.read(buf, zoom)
        for y in range(89 * zoom, 94 * zoom):
            i = (224 * y + 141) * zoom
            assert pixels[i:i + zoom] == bytes([1]) * zoom
            pixels[i:i + zoom] = bytes([2]) * zoom
        atlas.encode(buf, pixels, zoom)
    # O antigo desembarque agora faz parte do caminho da 94. Usar o
    # mesmo nome da Sea405 no cursor e no cadastro de rotas de Surf.
    coast = 0x4E24C8 + 987 * 12
    assert unpack_from("<H", buf, coast)[0] == 0x5E04
    assert unpack_from("<H", buf, coast + 12)[0] == 0x5E05
    buf[coast + 8:coast + 12] = buf[coast + 20:coast + 24]
    route = 0x523280 + 4 * 128 + 4
    assert buf[route:route + 2] == bytes([0, 94])
    buf[route] = 94


def flowers(buf, game):
    # A 85 usa seis blocos de recife com arte inteiramente primária.
    # Copiar só essas definições para posições vazias do banco da cidade
    # permite desenhar também as flores animadas na diagonal, dos dois lados.
    ids = {0x370, 0x378, 0x380, 0x388, 0x38F, 0x397}
    layout = game.layouts[1490]
    old, new = pointer(buf, layout + 20), pointer(buf, game.layouts[9] + 20)
    assert (old, new) == (0x10B8F60, 0x10B8F48)
    for lid, address in game.layouts.items():
        if pointer(buf, address + 20) == new or lid == 1490:
            blocks = b"".join(game.layout(lid)[1:3])
            used = {v & 1023 for v, in iter_unpack("<H", blocks) if v & 512}
            assert used == ids if lid == 1490 else ids.isdisjoint(used)
    for mid in ids:
        for field, size in ((12, 16), (16, 2)):
            delta = (mid - 512) * size
            a, b = (pointer(buf, bank + field) + delta for bank in (old, new))
            if field == 12:
                assert all((v & 1023) < 512 and v >> 12 < 6
                           for v in unpack_from("<8H", buf, a))
            assert not any(buf[b:b + size])
            buf[b:b + size] = buf[a:a + size]
    pack_into("<I", buf, layout + 20, ROM + new)


def prepare(src, compiled):
    game = Campaign(src)
    buf = bytearray(src)
    code, camera, offsets = compiled
    if (any(src[LINKS:GRID + 28*56*2]) or any(src[CAMERA:0x46E000])
            or CODE + len(code) > GRID or CAMERA + len(camera) > 0x46E000):
        raise ValueError("Rever espaço para as conexões, rotina ou grade")
    buf[CODE:CODE + len(code)] = code
    buf[CAMERA:CAMERA + len(camera)] = camera
    site = 0x151786
    assert src[site:site + 4] == common["call"](0x46DC60, site)
    buf[site:site + 4] = common["call"](CAMERA, site)
    for p, old, name in [(0x4EBD68, 0x0926A0A9, "gps"), (0x51EE28, 0x09545E21, "resume")]:
        assert unpack_from("<I", src, p)[0] == old
        pack_into("<I", buf, p, ROM + CODE + offsets[name] + 1)
    flowers(buf, game)
    spatial(buf)
    chart(buf)
    cursor = LINKS
    for key, direction, dx, dest in [(NORTH, 1, 19, SOUTH), (SOUTH, 2, -19, NORTH)]:
        p = pointer(src, game.headers[key] + 12)
        n = unpack_from("<I", src, p)[0]
        q = pointer(src, p + 4)
        rows = src[q:q + n * 12]
        assert all(d != direction for d, in iter_unpack("<I8x", rows))
        pack_into("<II", buf, p, n + 1, ROM + cursor)
        rows += pack("<IiBBxx", direction, dx, *dest)
        buf[cursor:cursor + len(rows)] = rows
        cursor += len(rows)
    assert cursor == CODE
    layout = game.layouts[game.lids[NORTH]]
    assert layout == 0x14C7044 and unpack_from("<II", src, layout) == (28, 34)
    assert pointer(src, game.layouts[9] + 12) == 0x12D8BE4
    a = pointer(src, layout + 12)
    buf[GRID:GRID + 28*56*2] = src[a:a + 28*34*2] + pack("<H", SEA) * (28 * 22)
    pack_into("<I", buf, layout + 4, 56)
    pack_into("<I", buf, layout + 12, ROM + GRID)
    return bytes(buf)


def plan(game):
    def rows(lid, width):
        return [list(row) for row in iter_unpack(f"<{width}H", game.layout(lid)[1])]

    north, south, city = rows(1490, 28), rows(1525, 8), rows(9, 40)
    assert north[31][11:17] == [REEF] * 6 and south[0] == [REEF] * 8
    north[31][11:17] = south[0][1:7] = [SEA] * 6
    for y in range(31, 56):
        left = max(10, min(19, y - 23))
        north[y][left] = north[y][left + 7] = REEF
    # Ombro da encosta. Terminar a diagonal na mesma margem de J9
    # que se vê a oeste de Coast04, incluindo as flores no sopé.
    for y in range(44, 49):
        end = 14 + y - 44
        north[y][:end] = [0x573 if y == 44 else 0x475] * end
        north[y][end] = 0x574
    for y in range(49, 56):
        north[y][:19] = [0x475] * 10 + city[y + 5][31:]
    return {NORTH: north, SOUTH: south}


def build(base, out):
    import migrar

    originals = migrar.pair(base)
    reference = json.loads(BASE.read_bytes())
    for ed, raw in originals.items():
        if sha256(raw).hexdigest() != reference[ed]["rom_sha256"]:
            raise ValueError(f"Base do #409 divergente em {ed}")
    compiled = assemble()
    prepared = {ed: prepare(data, compiled) for ed, data in originals.items()}
    edit = run_path(str(HERE.parent / "gen1-4-atlas-oeste/terreno.py"))["edit"]
    with TemporaryDirectory() as tmp:
        before, editor, after = (Path(tmp) / n for n in ("antes", "editor", "depois"))
        migrar.export(before, originals)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        migrar.export(editor, prepared)
        game, other = migrar.common(prepared)
        grids = plan(game)
        assert grids == plan(other)
        report = ["mapa\tx\ty\tantes\tdepois\n"]
        final = {ed: bytearray(data) for ed, data in prepared.items()}
        for key, grid in grids.items():
            lid = game.lids[key]
            w, h = len(grid[0]), len(grid)
            words = sum(grid, [])
            raw = edit(editor, game.names[key], w, h, words)
            (editor / f"data/layouts/J{lid}/map.bin").write_bytes(raw)
            old = game.layout(lid)[1]
            for i, value in enumerate(words):
                prev = unpack_from("<H", old, i * 2)[0]
                if value != prev:
                    report.append(f"{key[0]}.{key[1]}\t{i%w}\t{i//w}\t{prev:04X}\t{value:04X}\n")
            for buf in final.values():
                a = pointer(buf, game.layouts[lid] + 12)
                assert buf[a:a + len(raw)] == old
                buf[a:a + len(raw)] = raw
        final = {ed: bytes(data) for ed, data in final.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, originals, final, migrar.differences(before, after), after)
    (out / "montagem/grade.tsv").write_text("".join(report))
    preview = atlas.chart(final["Normal"])
    (out / "atlas.png").write_bytes(preview)
    manifest = out / "montagem/manifest.json"
    meta = json.loads(manifest.read_bytes())
    meta["atlas_sha256"] = sha256(preview).hexdigest()
    manifest.write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
