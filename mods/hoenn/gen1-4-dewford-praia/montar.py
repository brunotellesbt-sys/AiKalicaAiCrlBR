"""Recompor a orla comum de Dewford, Rotas 106/107 e ilha do porto."""

import json
import subprocess
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, pack, pack_into, unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]
from campanha import Campaign, pointer

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
TOWN, WEST, EAST, ISLAND = (0, 11), (0, 21), (0, 22), (76, 58)
MAPS = (TOWN, WEST, EAST, ISLAND)
CODE, TABLE, END = 0x4EBEB0, 0x4EBF80, 0x4EC180


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def coast(game):
    data = bytearray(game.data)
    bank = pointer(data, game.layouts[23] + 20)
    tiles, attrs = [pointer(data, bank + n) for n in (12, 16)]
    if {lid for lid, p in game.layouts.items() if pointer(data, p + 20) == bank} != {
        game.lids[k] for k in MAPS
    }:
        raise ValueError("Banco do porto compartilhado fora de Dewford")
    primary = pointer(data, pointer(data, game.layouts[23] + 16) + 12)
    original = {}
    used = set()
    for k in MAPS:
        desc, raw, border, *_ = game.layout(game.lids[k])
        original[k] = list(iter_unpack(f"<{desc['width']}H", raw))
        used.update(v & 1023 for (v,) in iter_unpack("<H", raw + border))
    cells = {k: list(map(list, original[k])) for k in MAPS}

    def words(mid):
        pos = primary + 16 * mid if mid < 512 else tiles + 16 * (mid - 512)
        return unpack_from("<8H", data, pos)

    def draw(mid, lower, upper=None, attr=None):
        if mid not in used and (
            any(words(mid)) or unpack_from("<H", data, attrs + 2 * (mid - 512))[0]
        ):
            raise ValueError(("Metatile ocupado", mid))
        pack_into(
            "<8H", data, tiles + 16 * (mid - 512), *lower, *(upper or words(mid)[4:])
        )
        if attr is not None:
            pack_into("<H", data, attrs + 2 * (mid - 512), attr)

    # A mesma areia e espuma da cidade, com o mar animado da paleta 4.
    sea, sand = words(0x170)[:4], words(0x124)[:4]
    for k, grid in cells.items():
        for y, row in enumerate(grid):
            for x, t in enumerate(row):
                if t & 1023 == 0x239:
                    row[x] |= 0x400
                if t == 0x3240:
                    row[x] = 0x1123
                elif t == 0x3241:
                    row[x] = 0x1125
                elif t in (0x3244, 0x3245, 0x3246):
                    row[x] = 0x112B + t - 0x3244
                elif t == 0x322A:
                    row[x] = 0x311C
                elif t == 0x3238:
                    row[x] = 0x111D

    # Fechar a faixa superior, mantendo a curva no pé da pedra inteira.
    west, island, east = cells[WEST], cells[ISLAND], cells[EAST]
    draw(0x2E8, words(0x11C)[4:], words(0x239)[4:], 0x1000)
    # Prolongar a areia por trás da face direita da rocha, sem mexer
    # no metatile primário usado nas demais rotas.
    draw(0x2EA, (0x41C6, 0x51D2, 0x41C7, 0x51D4), words(0x176)[4:], 0)
    draw(0x2EB, (0x41C6, 0x51D2, 0x41C7, 0x51D4), words(0x17E)[4:], 0x1000)
    west[9][74:76] = [0x111B, 0x46E8]
    west[10][74:76] = [0x16EA, 0x4643]
    west[11][74] = 0x16EB
    west[11][75] = 0x4643
    west[12][73:75] = [0x111B, 0x313D]
    for x in range(76, 93):
        grid, u, v = (west, x, 9) if x < 80 else (island, x - 80, 1)
        grid[v][u], grid[v + 1][u] = 0x46E8, 0x4643
    island[6][9], island[7][9] = 0x4639, 0x463A
    draw(0x2E9, sea, (0x5118, 0x59D1, 0x5DD2, 0), 0x1015)
    island[6][10], island[7][10] = 0x12E9, 0x112D

    # A faixa de perspectiva do telhado continua atrás da torre até a 106.
    for x in (77, 78, 79):
        west[15][x] = 0x3000 | (west[15][x] & 1023)

    # Duas praias da ponte. Cabos, tabuleiro e escadas mantêm seus níveis.
    draw(0x2B1, (0x5108, 0x41C7, 0x5DD2, 0x41C6))
    east[4][3] = 0x12E9
    east[17][7] = 0x1125
    east[18][5] = 0x0643
    # A ponta da barreira acompanha a curva da praia na mesma linha.
    # Dividir a primeira pedra entre dois blocos para que a espuma
    # e a pedra tenham mar animado sob todos os pixels transparentes.
    edge, rock = words(0x11D)[4:], words(0x1F9)[4:]
    draw(0x2EC, sea, (edge[0], rock[0], edge[2], rock[2]), 0x1015)
    draw(0x2EE, sea, (rock[1], 0, rock[3], 0), 0x1015)
    east[18][8:10] = [0x16EC, 0x16EE]
    for mid in (0x2B2, 0x2B3, 0x2B4):
        draw(mid, (*words(0x12C)[4:6], *sea[2:]))
    draw(0x2B5, (0x51D7, 0x5108, 0x41C7, 0x51D4))
    draw(0x2B9, (0x41C6, 0x51D2, 0x41C7, 0x51D4))
    draw(0x2BD, (0x41C6, 0x51D6, 0x41C7, 0x41C6))
    for mid in (0x2E0, 0x2E1):
        draw(mid, words(0x11C)[4:])

    # Na frente da banca, postes ao nível do piso, toldo acima do jogador.
    for mid in (0x287, 0x2E2, 0x2E4):
        top = words(mid)[4:]
        draw(
            mid,
            sand if mid == 0x2E4 else (0x5108, 0x41C7, 0x5118, 0x41C6),
            (top[0], 0x5DD4, top[2], 0x5DD2 if mid != 0x2E4 else 0x5118),
            0x1000 if mid == 0x2E4 else 0,
        )
    # O vão entre o poste e a escada tem areia por baixo da espuma.
    draw(0x2ED, sand, words(0x11C)[4:], 0x1021)
    east[15][4] = 0x32ED
    draw(0x2E3, sand, attr=0x1000)
    draw(0x2E7, sea, (0x5DD4, 0, 0x5108, 0x55D0), 0x1021)

    changes = defaultdict(list)
    table = bytearray()
    for k, grid in cells.items():
        # No Continue, levar somente quem salvou sobre copa ou antiga água
        # a pé para a areia livre mais próxima do mesmo lado do canal.
        occupied = {(o["x"], o["y"]) for o in game.map(k)["object_events"]}
        safe = [
            (x, y)
            for y, row in enumerate(grid)
            for x, t in enumerate(row)
            if t in (0x3124, 0x311C, 0x313D, 0x313E) and (x, y) not in occupied
        ]
        pairs = bytearray()
        for y, row in enumerate(grid):
            for x, t in enumerate(row):
                old = original[k][y][x]
                if old == t:
                    continue
                changes[k].append((x, y, old, t))
                if (
                    not old & 0xC00
                    and old >> 12 in (0, 3)
                    and (t & 0xC00 or t >> 12 == 1)
                ):
                    area = safe
                    if k == WEST:
                        area = [(u, v) for u, v in safe if (u >= 74) == (x >= 73)]
                    elif k == EAST:
                        area = [(u, v) for u, v in safe if (v < 8) == (y < 8)]
                    elif k == TOWN:
                        area = [
                            (u, v)
                            for u, v in safe
                            if (u >= 14 and v < 7) == (x >= 13 and y < 7)
                        ]
                    u, v = min(
                        area,
                        key=lambda q: (abs(q[0] - x) + abs(q[1] - y), abs(q[0] - x)),
                    )
                    pairs.extend((x, y, u, v))
        table.extend(pack("<BBH", *k, len(pairs) // 4) + pairs)
    table.extend(bytes(4))
    return data, dict(changes), table


def hooks(data, game, table):
    # Em y >= 20, as câmeras da 107 e de Dewford desenham o fundo
    # fora da grade. O lado da praia continua com 0x125 em x=8.
    # Para x>8 usar mar (0x170) em vez de repetir o recife (0x1F9).
    for site, middle in [(0x1516F6, "9843"), (0x151978, "40429843")]:
        old = bytes.fromhex("d323" + middle + "fa30ff30")
        if data[site : site + len(old)] != old:
            raise ValueError(f"Borda da Rota 107 alterada em {site:#x}")
        data[site : site + len(old)] = bytes.fromhex("4a23" + middle + "7130ff30")
    objects = pointer(data, pointer(data, game.headers[EAST] + 4) + 4)
    pair = objects + 7 * 24
    if [unpack_from("<BBxxHH", data, pair + 24 * i) for i in range(2)] != [
        (8, 21, 1, 15),
        (9, 83, 2, 15),
    ]:
        raise ValueError("Conferir a banca da 107")
    with TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "arm-none-eabi-as",
                "--defsym",
                f"CASAL={0x8000000 + pair}",
                "--defsym",
                f"TABELA={0x8000000 + TABLE}",
                HERE / "costa.s",
                "-o",
                "costa.o",
            ],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            [
                "arm-none-eabi-objcopy",
                "-O",
                "binary",
                "-j",
                ".text",
                "costa.o",
                "costa.bin",
            ],
            cwd=tmp,
            check=True,
        )
        symbols = subprocess.check_output(
            ["arm-none-eabi-nm", "-g", "costa.o"], cwd=tmp, text=True
        )
        names = {
            name: CODE + int(v, 16)
            for v, t, name in (line.split() for line in symbols.splitlines())
            if t == "T"
        }
        code = (Path(tmp) / "costa.bin").read_bytes()
    if any(data[CODE:END]) or len(code) > TABLE - CODE or len(table) > END - TABLE:
        raise ValueError(("Reserva ocupada", len(code), len(table)))
    data[CODE : CODE + len(code)] = code
    data[TABLE : TABLE + len(table)] = table
    for site, previous, label in [
        (0x12A1E0, bytes.fromhex("1b021b0c"), "feira"),
        (0x1A7FE2, common["call"](0x4EBD88, 0x1A7FE2), "retorno"),
    ]:
        if data[site : site + 4] != previous:
            raise ValueError(label)
        data[site : site + 4] = common["call"](names[label], site)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    prior = json.loads((HERE.parent / "gen1-4-rota90/manifest.json").read_bytes())
    prepared = {}
    rows, targets = {}, bytearray()
    for ed, src in raw.items():
        if sha256(src).hexdigest() != prior[ed]["rom_sha256"]:
            raise ValueError("Usar o par de ROMs do #357")
        game = Campaign(src)
        data, changes, table = coast(game)
        hooks(data, game, table)
        if prepared and (changes != rows or table != targets):
            raise ValueError("Diferença entre as duas edições")
        prepared[ed] = bytes(data)
        rows, targets = changes, table

    with TemporaryDirectory() as tmp:
        before, folder, after = [Path(tmp) / n for n in ("base", "editor", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        migrar.export(folder, prepared)
        paths = set()
        report = ["mapa\tx\ty\tantes\tdepois\n"]
        for k in MAPS:
            lid = game.lids[k]
            common["edit"](folder, lid, game.names[k], rows[k])
            paths.add(f"data/layouts/J{lid}/map.bin")
            report.extend(
                f"{game.names[k]}\t{x}\t{y}\t{a:04X}\t{b:04X}\n"
                for x, y, a, b in rows[k]
            )
        final = {ed: patch(data, folder, paths) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, migrar.differences(before, after), after)
        (out / "grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
