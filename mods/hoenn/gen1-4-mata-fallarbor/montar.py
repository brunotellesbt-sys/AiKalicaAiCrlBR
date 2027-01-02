"""Fallarbor, bordas de mata e encosta nas três câmeras vizinhas."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

BASE = HERE.parent / "gen1-4-mar-85-94/manifest.json"
camera = run_path(str(HERE.parent / "gen1-4-curvas-surf/montar.py"))
CITY, EAST, WEST = (0, 13), (0, 28), (0, 29)
DIR = camera["DIR"]
# Espaço restante das reservas de gen1-4-vistas-376 e gen1-4-cameras-376.
STAMPS, BANDS, LIMIT = 0x46F780, 0x479300, 0x479400


def install(data, edition):
    return camera["transform"](data, edition, False, HERE)


def parent(data, edition):
    return camera["transform"](data, edition, True, HERE)


def roof(game, buf):
    # O cabeçalho da 113 usa o banco original. Completar só a definição
    # vazia do beiral que já é visível na grade conectada de Fallarbor.
    home, route = (pointer(buf, game.layouts[lid] + 20) for lid in (14, 29))
    assert (home, route) == (0x11C6974, 0x10B8FA8)
    src, dst = (pointer(buf, bank + 12) + 16 * 0x19C for bank in (home, route))
    for lid, layout in game.layouts.items():
        bank = pointer(buf, layout + 20)
        if pointer(buf, bank + 12) == dst - 16 * 0x19C:
            for grid in game.layout(lid)[1:3]:
                if any(v & 1023 == 0x39C for v, in iter_unpack("<H", grid)):
                    raise ValueError(f"Beiral já usado em J{lid}")
    assert not any(buf[dst:dst+16])
    assert all(unpack_from("<H", buf, pointer(buf, bank + 16) + 2*0x19C)[0] == 0
               for bank in (home, route))
    buf[dst:dst+16] = buf[src:src+16]


def paint(project, game):
    edit = run_path(str(HERE.parent / "gen1-4-atlas-oeste/terreno.py"))["edit"]
    grids = {}
    for key in (CITY, EAST):
        desc, raw, *_ = game.layout(game.lids[key])
        grids[key] = [list(r) for r in iter_unpack(f"<{desc['width']}H", raw)]
    town, route = grids[CITY], grids[EAST]
    assert (len(town), len(town[0]), len(route), len(route[0])) == (28, 20, 20, 100)
    # As peças 26B e 273 continuam uma árvore da coluna anterior.
    # Na primeira coluna, fechar o lado exposto sem alterar altura ou colisão.
    assert town[27][0] == 0x673 and route[19][1] == 0x60F
    # Recuar a primeira árvore até o mesmo alinhamento da última da 114.
    # O jogador em (1,26) continua no chão, agora com a cabeça à vista.
    assert town[26][:2] == [0x3206, 0x3207]
    town[26][:2] = [0x3279, 0x3279]
    town[27][:3] = [0x606, 0x607, 0x60E]
    for y in range(15, 19):
        assert route[y][2] & 1023 == (0x273 if y % 2 else 0x26B)
        route[y][2] = (route[y][2] & ~1023) | (0x20E if y % 2 else 0x206)
    # Conservar 273 em (2,19) para unir a copa iniciada em (1,19).
    route[19][1] = 0x674

    # Estender só a prancheta de revisão. As seis linhas abaixo da cidade e
    # a faixa sob a 113 pertencem ao fundo, sem terreno ou conexão novos.
    def forest(y):
        return [0x673, 0x674] if y % 2 else [0x66B, 0x66C]

    canvas = [row + (route[y][:8] if y < 20 else forest(y)*4)
              for y, row in enumerate(town)]
    canvas.extend(forest(y)*14 for y in range(28, 34))
    for y in range(20, 27):
        canvas[y][20] = 0x60E if y % 2 else 0x606
    # Árvore inteira acima do barranco e curva final dos dois patamares da 114.
    canvas[28][:3] = [0x60E, 0x60F, 0x606]
    canvas[29][:3] = [0x679, 0x679, 0x60E]
    canvas[30][:3] = [0x621, 0x622, 0x606]
    canvas[31][:3] = [0x63D, 0x62A, 0x60E]
    canvas[32][:3] = [0x645, 0x62A, 0x606]
    canvas[33][:3] = [0x645, 0x62A, 0x60E]
    data = edit(project, game.names[CITY], 28, 34, sum(canvas, []))
    rows = list(iter_unpack("<28H", data))
    west = {(x, y): rows[y][x] & 1023 for y in range(28, 34) for x in range(3)
            if rows[y][x] != forest(y)[x % 2]}
    east = {(20, y): rows[y][20] & 1023 for y in range(20, 27)}
    # A borda própria da 113 usa cinza vulcânica. Prolongar o mesmo solo
    # de Fallarbor na faixa de oito colunas compartilhada pelas câmeras.
    shared = {(x, y): rows[y][20+x] & 1023 for x in range(8) for y in range(20, 27)}
    views = {CITY: west | east, EAST: shared,
             WEST: {(x+40, y): v for (x, y), v in west.items()}}
    fields = {}
    for key, values in grids.items():
        w, h = len(values[0]), len(values)
        raw = edit(project, game.names[key], w, h, sum(values, []))
        if key == CITY:
            assert raw == b"".join(pack("<20H", *r[:20]) for r in rows[:28])
        path = game.layout(game.lids[key])[0]["blockdata_filepath"]
        (project / path).write_bytes(raw)
        fields[key] = raw
    return fields, views


def project_views(game, buf, views):
    # O leitor existente só consulta estas faixas no fundo indefinido.
    # Mover três padrões de 2×2 e suas referências para ampliar o diretório.
    first = DIR + 56 * 8
    art, size = first + 4, 8 * len(views)
    assert not any(buf[first:art]) and not any(buf[STAMPS:STAMPS+size])
    assert not any(buf[BANDS:LIMIT]) and STAMPS + size <= 0x46F800
    buf[STAMPS:STAMPS+size] = buf[art:art+size]
    layouts = {game.layouts[game.lids[k]] + 0x08000000 for k in views}
    for slot in range(DIR, first, 8):
        layout, off, length = unpack_from("<IHH", buf, slot)
        assert layout and layout not in layouts and not length % 6
        for ref in range(DIR + off + 4, DIR + off + length, 6):
            addr = DIR + unpack_from("<H", buf, ref)[0]
            if art <= addr < art + size:
                pack_into("<H", buf, ref, addr + STAMPS - art - DIR)
    cursor = BANDS
    for key, points in views.items():
        lid = game.lids[key]
        desc = game.layout(lid)[0]
        w, h = desc["width"], desc["height"]
        assert all(0 <= x < w+8 and 0 <= y < h+8 and (x >= w or y >= h)
                   for x, y in points)
        records = b"".join(pack("<4BH", a+7, b+7, c+7, d+7, t | 0x8000)
                           for a, b, c, d, t in camera["rectangles"](points))
        if key == EAST:
            # O leitor indexa os padrões de 2×2 pela paridade de (x+7, y+7).
            records = bytearray()
            for left, right in ((0, 1), (2, 7)):
                stamp = STAMPS + size
                assert not any(buf[stamp:stamp+8]) and stamp+8 <= 0x46F800
                pattern = [points[left+x, 20+y] for y in (1, 0) for x in (1, 0)]
                for (x, y), tile in points.items():
                    if left <= x <= right:
                        assert tile == pattern[(x+7)%2 + 2*((y+7)%2)]
                pack_into("<4H", buf, stamp, *pattern)
                records += pack("<4BH", left+7, right+7, 27, 33, stamp-DIR)
                size += 8
        assert cursor + len(records) <= LIMIT
        buf[cursor:cursor+len(records)] = records
        pack_into("<IHH", buf, first, game.layouts[lid] + 0x08000000, cursor-DIR, len(records))
        cursor += len(records)
        first += 8
    pack_into("<I", buf, first, 0)


def resume(game, buf, fields):
    # A tabela do Continue da 114 termina logo antes de J14. Mover
    # apenas a grade, sem mudar o layout ativo ou as coordenadas salvas.
    layout = game.layouts[14]
    table, old, new = 0x4F2FB0, 0x4F3000, 0x126B040
    size = len(fields[CITY])
    assert pointer(buf, layout + 12) == old and buf.count(pack("<I", 0x08000000 + old)) == 1
    assert not any(buf[table:old]) and not any(buf[new:new+size])
    assert pointer(buf, 0x4EE428) == 0x4F2001
    buf[new:new+size] = fields[CITY]
    pack_into("<I", buf, layout + 12, 0x08000000 + new)
    buf[old:old+size] = bytes(size)
    # A janela salva mede 15×14. Cobrir a câmera local e a do vizinho
    # com pares exatos, para preservar estados dinâmicos e outras edições.
    changes = bytearray()
    for key, other, dx in ((CITY, WEST, 40), (EAST, CITY, 20)):
        desc, raw, *_ = game.layout(game.lids[key])
        for i, (a, b) in enumerate(zip(iter_unpack("<H", raw), iter_unpack("<H", fields[key]))):
            if a == b:
                continue
            y, x = divmod(i, desc["width"])
            assert x < 7
            for num, u in ((key[1], x), (other[1], x+dx)):
                changes += pack("<4BHH", 0, num, u+7, y+7, a[0], b[0])
                # Saves anteriores à abertura sob as copas, inclusive os
                # convertidos pela tabela do #234 durante este Continue.
                if key == CITY and y == 26:
                    changes += pack("<4BHH", 0, num, u+7, y+7, a[0] | 0x400, b[0])
    changes += bytes(2)
    assert table+len(changes) <= old+size
    buf[table:table+len(changes)] = changes


def build(base, out):
    # A regressão de habitats recupera a ROM anterior com python -BS, sem PIL.
    # Só a montagem precisa do exportador gráfico do Porymap.
    import migrar

    originals = migrar.pair(base)
    meta = json.loads(BASE.read_bytes())
    prepared = {}
    for ed, raw in originals.items():
        if sha256(raw).hexdigest() != meta[ed]["rom_sha256"]:
            raise ValueError(f"Base do #410 divergente em {ed}")
        buf = bytearray(raw)
        roof(Campaign(raw), buf)
        prepared[ed] = bytes(buf)
    with TemporaryDirectory() as tmp:
        before, editor, after = (Path(tmp) / d for d in ("antes", "editor", "depois"))
        migrar.export(before, originals)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        migrar.export(editor, prepared)
        games = migrar.common(prepared)
        fields, views = paint(editor, games[0])
        report = ["tipo\tmapa\tx\ty\tantes\tdepois\n"]
        final = {}
        for (ed, raw), game in zip(prepared.items(), games, strict=True):
            buf = bytearray(raw)
            for key, data in fields.items():
                lid = game.lids[key]
                desc, old, *_ = game.layout(lid)
                pos = pointer(raw, game.layouts[lid]+12)
                assert len(old) == len(data) and old == raw[pos:pos+len(old)]
                buf[pos:pos+len(old)] = data
                if ed == "Normal":
                    for i, ((a,), (b,)) in enumerate(zip(iter_unpack("<H", old), iter_unpack("<H", data))):
                        if a != b:
                            assert (a ^ b) < 1024
                            y, x = divmod(i, desc["width"])
                            report.append(f"grade\t0.{key[1]}\t{x}\t{y}\t{a:04X}\t{b:04X}\n")
            resume(game, buf, fields)
            project_views(game, buf, views)
            final[ed] = bytes(buf)
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, originals, final, migrar.differences(before, after), after)
    for key, points in views.items():
        for (x, y), value in sorted(points.items()):
            report.append(f"fundo\t0.{key[1]}\t{x}\t{y}\t-\t{value:03X}\n")
    (out / "montagem/grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
