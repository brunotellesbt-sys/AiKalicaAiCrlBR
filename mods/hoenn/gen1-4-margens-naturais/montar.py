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


# Blocos nativos do banco primário, legíveis também do outro lado da conexão.
# O ponto final preserva o tile original. Cada letra tem largura de um metatile.
TILES = {
    "<": 0x10C,
    "-": 0x10D,
    ">": 0x10E,  # espuma norte
    "s": 0x115,
    "]": 0x116,  # areia
    "L": 0x125,
    "R": 0x126,  # curvas internas da espuma
    "(": 0x1EB,
    "=": 0x1E6,
    ")": 0x1EA,  # areia para grama
    "g": 0x001,
    ",": 0x008,
    "'": 0x009,
    "o": 0x005,
    "a": 0xBD,
    "b": 0xBE,
    "c": 0xBF,  # início da clareira a leste
    "/": 0x00E,
    "\\": 0x00F,  # topo em terra
    "A": 0x014,
    "B": 0x015,
    "C": 0x01C,
    "D": 0x01D,
}
WEST = (
    ".....<--->........",
    "...<-LssssR---->..",
    "..<Ls(======)ssR>.",
    "--Ls('/\\/\\/\\,)ssR>",
    "s(==o'ABABABg'=)s]",
    "='/\\/\\CDCDCD/\\/\\(]",
    ",'ABABABABABABABo)",
    "/\\CDCDCDCDCDCDCD/\\",
    "ABABABABABABABABAB",
)
EAST = (
    ".........",
    ".........",
    "..<->....",
    "<-LsR>...",
    "(=)ssR->.",
    "/\\g)sssR>",
    "AB,'==)s]",
    "CD/\\'g,)]",
    "ABABabcg]",
)


def cells(game):
    desc, grid, *_ = game.layout(LAYOUT)
    if game.lids[ROUTE] != LAYOUT or (desc["width"], desc["height"]) != (76, 80):
        raise ValueError("A conexão da Rota 97 mudou")
    rows = []
    for start, lines in [(0, WEST), (26, EAST)]:
        for y, line in enumerate(lines, 71):
            for x, symbol in enumerate(line, start):
                if symbol == ".":
                    continue
                (old,) = unpack_from("<H", grid, 2 * (76 * y + x))
                # Manter a colisão e usar a altura das árvores inacessíveis.
                new = 0x400 | TILES[symbol]
                if old & 0xC00 != 0x400 or 18 <= x <= 25:
                    raise ValueError(f"Margem invadiu o Surf em {x},{y}")
                if old != new:
                    rows.append((x, y, old, new))
    return rows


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
