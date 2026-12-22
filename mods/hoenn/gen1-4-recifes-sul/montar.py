"""Edição local do porto de Circuit Town e dos recifes de Hoenn no Porymap."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-eventos-obrigatorios"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
SEA, REEF, BACK = 0x1170, 0x15F9, 0x1570
PORT, WEST, EAST, REEF_130, SOUTH = (37, 44), (0, 41), (0, 42), (0, 45), (0, 46)


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def design(key, grid):
    if key == PORT:
        # A cerca contorna o beiral. A rua dobra uma casa antes e segue ao deque.
        grid[4][61] = 0x04ED
        grid[5][59:62] = [0x3004, 0x04EC, 0x04FD]
        grid[6][59:61] = [0x3164, 0x04FC]
        grid[7][60] = 0x3164
        # Preservar os sete desenhos da cobertura e sua altura.
        for x in range(61, 68):
            grid[6][x] |= 0x400
    elif key == SOUTH:
        # Rota 131. Fechar a ponta do maciço e completar os dois recifes.
        grid[34][48], grid[35][48], grid[36][48] = 0x1576, 0x157C, 0x0584
        grid[32][49:51] = [0x0550, 0x0551]
        grid[33][49:51] = [0x0558, 0x0559]
        grid[33][52:54] = [0x157D, 0x157E]
        # A fileira de pedrinhas já vem das águas ao sul (455 e 456).
        for y in (38, 39):
            grid[y][48:60] = [SEA] * 12
    elif key == REEF_130:
        # A água vai até a fileira da 131. Na saída para o canal 459
        # nada deve bloquear a água acima da fileira do próprio canal.
        for y in (38, 39):
            grid[y][:11] = [SEA] * 11
            grid[y][37:39] = [SEA, SEA]
        # Base do maciço a leste e linha contínua até a Rota 129.
        grid[35][53:61] = [0x1572, 0x057B, 0x14B4] + [0x1071] * 3 + [0x14B4, 0x1576]
        grid[36][53:61] = [0x14B4] + [0x1071] * 6 + [0x157C]
        grid[37][51:60] = [0x0479] * 9
        grid[38][43:] = [REEF] * 37
        grid[39][42:44] = [REEF, REEF]
    elif key == WEST:
        # Rota 126. Deixar o limite visível também à esquerda das rochas.
        for y in range(78):
            grid[y][1] = REEF
            for x in range(2, 6):
                if grid[y][x] == 0x0613:
                    grid[y][x] = 0x1213
        # Duas formações com topo, encosta e base. O canal fica livre em y=78.
        for x, width in ((33, 3), (38, 4)):
            for y, left in enumerate((0x0738, 0x0740, 0x0748), 75):
                grid[y][x:x + width] = [left] + [left + 1] * (width - 2) + [left + 2]
        grid[77][53:56] = [0x0749] * 3
        grid[77][46:48] = [SEA, SEA]
        # As laterais encontram as colunas 0 e 7 da conexão 93.97.
        for x in range(1, 80):
            if 36 <= x <= 41:
                continue
            grid[78][x] = REEF
            grid[79][x] = REEF if x in (35, 42) else BACK
    elif key == EAST:
        # Rota 127. Prolongar a linha da 126 até o penhasco, sem degraus.
        for y in range(70, 78):
            for x in range(7):
                if grid[y][x] in (0x0613, 0x0617):
                    grid[y][x] = SEA
        grid[78][:8] = [REEF] * 8
        grid[79][1] = REEF  # junção com a lateral oeste da 128
    else:
        raise ValueError(key)


def plan(game, key):
    lid = game.lids[key]
    info, data, _, _ = game.layout(lid)
    width = info["width"]
    cells = [v for (v,) in iter_unpack("<H", data)]
    grid = [cells[i:i + width] for i in range(0, len(cells), width)]
    design(key, grid)
    return [(x, y, cells[y * width + x], v) for y, row in enumerate(grid)
            for x, v in enumerate(row) if cells[y * width + x] != v]


def projections(data):
    # Tabela ordenada do #316. As coordenadas da janela têm margem de sete.
    # Só se aplica fora de mapas carregados. A colisão pertence à grade.
    table = 0x479B00
    count, = unpack_from("<I", data, table)
    previous = set(unpack_from(f"<{count}I", data, table + 4))

    def cell(group, number, x, y):
        return (group << 24) | (number << 16) | ((x + 7) << 8) | (y + 7)

    # A orla da 126 agora fica na grade real, duas linhas acima da divisa.
    remove = {cell(93, 97, x, 0) for x in (*range(-7, 0), *range(8, 15))}
    # Cotovelo 126/127/128 e continuidade da borda entre a 131 e a 130.
    add = {cell(0, 43, x, -2) for x in range(-7, 0)}
    add.update(cell(0, 41, 81, y) for y in range(80, 87))
    add.update(cell(0, 45, x, 40) for x in range(-7, 11))
    if not remove <= previous or previous & add or len(previous) != count:
        raise ValueError("Revisar os prolongamentos do mar")
    new = sorted((previous - remove) | add)
    end = table + 4 * (1 + len(new))
    if end > 0x47A400 or any(data[table + 4 * (count + 1):end]):
        raise ValueError("Sem espaço para os prolongamentos")
    buf = bytearray(data)
    pack_into(f"<{1 + len(new)}I", buf, table, len(new), *new)
    return bytes(buf)


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    ref = json.loads((BASE / "manifest.json").read_bytes())
    for ed, data in source.items():
        if sha256(data).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError(f"Base incorreta em {ed}")
    game, hard = migrar.common(source)
    report = ["mapa\tx\ty\tantes\tdepois\n"]
    with TemporaryDirectory() as tmp:
        editor, after = Path(tmp) / "editor", Path(tmp) / "final"
        migrar.export(editor, source)
        changes = set()
        for key in (PORT, WEST, EAST, REEF_130, SOUTH):
            lid = game.lids[key]
            rows = plan(game, key)
            if not rows or rows != plan(hard, key):
                raise ValueError(key)
            common["edit"](editor, lid, game.names[key], rows)
            changes.add(f"data/layouts/J{lid}/map.bin")
            for x, y, old, new in rows:
                report.append(f"{key[0]}.{key[1]}\t{x}\t{y}\t{old:04X}\t{new:04X}\n")
        final = {ed: projections(patch(data, editor, changes)) for ed, data in source.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(output, source, final, changes, after)
    (output / "grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
