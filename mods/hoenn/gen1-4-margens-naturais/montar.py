"""Margens inacessíveis da Rota 97. Editar no Porymap e renovar a janela de Continue."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / k) for k in ("porymap", "hoenn")]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
ROUTE, LAYOUT = (96, 12), 1837
VIEW = 0x51EF00


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


# Banco primário comum. A grama fica sob as copas, e a terra afina
# nas diagonais entre a mata e a água. Não abrir praia ou desembarque.
RIM = {
    # Só o contorno gráfico muda nos três blocos navegáveis. Todos os
    # blocos da família 128..12C mantêm o comportamento de Surf 0x15.
    (18, 75): (0x112B, 0x1129),
    (18, 76): (0x112B, 0x112A),
    (25, 75): (0x112C, 0x1128),
}


def cells(game):
    desc, grid, *_ = game.layout(LAYOUT)
    if game.lids[ROUTE] != LAYOUT or (desc["width"], desc["height"]) != (76, 80):
        raise ValueError("A conexão da Rota 97 mudou")
    rows = []

    def place(x, y, old_mask, tile):
        (old,) = unpack_from("<H", grid, 2 * (76 * y + x))
        if old & 0xC00 != old_mask or (
            18 <= x <= 25 and RIM.get((x, y)) != (old, tile)
        ):
            raise ValueError(f"Margem invadiu o Surf em {x},{y}")
        if old != tile:
            rows.append((x, y, old, tile))

    def bank(x, y, *tiles):
        for i, tile in enumerate(tiles):
            place(x + i, y, 0x400, 0x400 | tile)

    def trees(x, top, finish=False):
        # Fechar as duas últimas árvores orientais antes da borda do mapa.
        # Os demais troncos continuam com a fase das árvores da Rota 18.
        bank(x, top, 0xE, 0xF)
        for y in range(top + 1, 79 if finish else 80):
            half = 0x14 if (y - top) % 2 else 0x1C
            bank(x, y, half, half + 1)
        if finish:
            bank(x, 79, 0x24, 0x25)

    # Oeste. A curva desce uma coluna por vez até o barranco do canal.
    for i, y in enumerate((74, 74, 74, 72, 72, 72, 72, 74, 76)):
        trees(2 * i, y)
    bank(0, 73, *([0x133] * 5), 0x132)
    bank(5, 72, 0x27A)
    bank(6, 71, 0x132, *([0x133] * 6), 0x134, 0x27C)
    bank(14, 72, 0x134, 0x27C)
    bank(14, 73, 0x008, 0x134, 0x27C)
    bank(16, 74, 0x134, 0x27C)
    bank(16, 75, 0x001, 0x134)

    # Leste. As copas fecham a curva até a diagonal vista da Rota 18.
    trees(26, 76)
    trees(28, 74)
    trees(30, 75, finish=True)
    trees(32, 77, finish=True)
    bank(26, 75, 0x132, 0x008)
    bank(26, 74, 0x27A, 0x132)
    bank(28, 73, 0x27A, 0x132, 0x134, 0x27C)
    bank(30, 74, 0x001, 0x134, 0x27C)
    bank(32, 75, 0x134, 0x27C)
    bank(32, 76, 0x008, 0x134, 0x129)
    for y in range(77, 80):
        bank(34, y, 0x12A)
    for (x, y), (_, tile) in RIM.items():
        place(x, y, 0, tile)
    return sorted(rows, key=lambda cell: (cell[1], cell[0]))


def extend_view(rom, extra):
    """Manter a ordem #307 → #308 → atual do atualizador de Continue já instalado."""
    if unpack_from("<I", rom, 0x51EE24) != (0x08000000 + VIEW,):
        raise ValueError("Atualizador da janela do #308 ausente")
    pairs = {}
    maps = {}

    def read(data, pos):
        (count,) = unpack_from("<H", data, pos)
        pos += 2
        index = []
        for _ in range(count):
            pair = unpack_from("<HH", data, pos)
            pos += 4
            index.append(pairs.setdefault(pair, len(pairs)))
        while True:
            (key,) = unpack_from("<H", data, pos)
            pos += 2
            if key == 0xFFFF:
                return pos
            (size,) = unpack_from("<H", data, pos)
            pos += 2
            stream = maps.setdefault(key, bytearray())
            for _ in range(size):
                x, y, i = unpack_from("<BBB", data, pos)
                stream.extend((x, y, index[i]))
                # FillConnection também preenche a diagonal nordeste da Rota 18,
                # além dos 60 blocos da sua largura. O gerador comum só inclui
                # a parte ortogonal. As coordenadas da tabela já somam 7.
                if key == (96 | 12 << 8) and 28 <= x - 7 < 35 and 73 <= y - 7 < 80:
                    corner = maps.setdefault(37 | 36 << 8, bytearray())
                    corner.extend((x + 32, y - 80, index[i]))
                pos += 3
            pos += size % 2

    old_end = read(rom, VIEW)
    if read(extra, 0) != len(extra):
        raise ValueError("Dados extras após a tabela de Continue")
    table = bytearray(pack("<H", len(pairs)))
    for pair in pairs:
        table += pack("<HH", *pair)
    for key, stream in maps.items():
        table += pack("<HH", key, len(stream) // 3) + stream
        if len(stream) % 2:
            table.append(0)
    table += b"\xff\xff"
    end = VIEW + len(table)
    if not old_end <= end <= ADAPTER or any(rom[old_end:end]):
        raise ValueError("Sem espaço no fim da tabela do #308")
    return table


# O adaptador de Water Path (surf.s, graphics) recebe em r0 o layout de
# destino e em r9 o banco de origem. Reutilizar suas mesmas instruções
# com os literais da Rota 97 e da Rota 18, delegando os demais casos.
ADAPTER = 0x51FF80
PREVIOUS = 0x516158
CALL_SITE = 0x1A6F50


def join(rom):
    from campanha import pointer

    layout97, layout18 = 0x51E118, 0x138FCB4
    a, b = (pointer(rom, layout + 16) for layout in (layout97, layout18))
    if (a, b) != (0x10B81E0, 0x10B8960) or rom[a : a + 12] != rom[b : b + 12]:
        raise ValueError("Arte primária ou paleta incompatível na divisa")
    call = common["call"]
    if rom[CALL_SITE : CALL_SITE + 4] != call(PREVIOUS, CALL_SITE) or unpack_from(
        "<5I", rom, PREVIOUS + 32
    ) != (0x093CC338, 0x090B8960, 0x094D2474, 0x090B81E0, 0x08477FA1):
        raise ValueError("Adaptador anterior de Water Path divergente")
    # A chamada original carrega apenas o gráfico primário. Manter a
    # troca de paletas, metatiles, animações e banco secundário do motor.
    literal = (layout97, b, layout18, a, PREVIOUS + 1)
    code = rom[PREVIOUS : PREVIOUS + 32] + pack(
        "<5I", *(0x08000000 + p for p in literal)
    )
    if any(rom[ADAPTER : ADAPTER + len(code)]):
        raise ValueError("Fim da reserva da Rota 97 ocupado")
    rom[ADAPTER : ADAPTER + len(code)] = code
    rom[CALL_SITE : CALL_SITE + 4] = call(ADAPTER, CALL_SITE)


def patch(rom, folder, changes, extra):
    from aplicar_edicoes import patch as apply_grid

    final = bytearray(apply_grid(rom, folder, changes))
    table = extend_view(rom, extra)
    final[VIEW : VIEW + len(table)] = table
    join(final)
    return bytes(final)


def build(base, out):
    import migrar

    raw = migrar.pair(base)
    prior = json.loads((HERE.parent / "gen1-4-saida-104/manifest.json").read_bytes())
    for ed, rom in raw.items():
        if sha256(rom).hexdigest() != prior[ed]["rom_sha256"]:
            raise ValueError(f"Base diferente do #308 em {ed}")
    with TemporaryDirectory() as temp:
        ref, folder, rebuilt = [Path(temp) / p for p in ("base", "porymap", "relido")]
        migrar.export(ref, raw)
        archive = base / migrar.ARCHIVE.name
        migrar.check_archive(ref, archive)
        with ZipFile(archive) as z:
            z.extractall(folder)
        game = migrar.Campaign(raw["Normal"])
        rows = cells(game)
        common["edit"](folder, LAYOUT, game.names[ROUTE], rows)
        changes = migrar.differences(ref, folder)
        if changes != {"data/layouts/J1837/map.bin"}:
            raise ValueError(changes)
        tables = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"]
        extra = tables({ROUTE: rows}, game)
        final = {ed: patch(rom, folder, changes, extra) for ed, rom in raw.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Projeto e ROMs divergentes")
        migrar.save_pair(out, raw, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
