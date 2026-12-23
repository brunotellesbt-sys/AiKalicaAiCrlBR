"""Corrigir o entroncamento da Rota 90 e a leitura das falas extras de batalha."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-recifes-sul"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
SEA, REEF = 0x1170, 0x15F9
NORTH, TURN, WEST = (94, 25), (94, 52), (94, 27)
ROM = 0x08000000
ROUTE = (0, 44)
GRID = 0x122BE00


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def battle(buf):
    # As duas tabelas não tinham falas quando foram unificadas em ilhotas-surf.
    # Os tiles dos oito ginásios passaram a ocupar parte da mesma faixa.
    # Manter o comportamento de duas tabelas vazias, sem indexar os gráficos.
    for addr in (0x233A2C, 0x233A38, 0x233DAC, 0x233DC8):
        if unpack_from("<I", buf, addr)[0] != 0x0922B200:
            raise ValueError("Rever as tabelas de falas de batalha")
    # ShouldDoTrainerSlide retorna FALSE. SetTrainerSlideMessage mantém o
    # campo nulo usando a gravação original em gBattleStruct + 0x334.
    if (buf[0x233A3C:0x233A40] != bytes.fromhex("f0b54e46")
            or buf[0x2339C0:0x2339CE] != bytes.fromhex("cb00591a164b10b504001868154b")
            or buf[0x2339F2:0x2339FE] != bytes.fromhex("cd229200835010bc01bc0047")
            or unpack_from("<I", buf, 0x233A30)[0] != 0x020000D0):
        raise ValueError("Rever as funções de falas de batalha")
    buf[0x233A3C:0x233A40] = bytes.fromhex("00207047")  # movs r0,0 / bx lr
    # ldr r0,[pc,108] / movs r3,0 / ldr r0,[r0] / movs r2,205 / lsls r2,2 / str r3,[r0,r2] / bx lr
    buf[0x2339C0:0x2339CE] = bytes.fromhex("1b4800230068cd22920083507047")


def prepare(data):
    from campanha import Campaign
    from mapa import pointer
    game = Campaign(data)
    buf = bytearray(data)
    battle(buf)

    def shift(key, other, direction, old, new):
        links = pointer(data, game.headers[key] + 12)
        count, = unpack_from("<I", data, links)
        start = pointer(data, links + 4)
        pos, = [p for p in range(start, start + 12 * count, 12)
                if unpack_from("<IiBB", data, p) == (direction, old, *other)]
        pack_into("<i", buf, pos + 4, new)

    # A 129 termina antes do início da saída oeste para as cavernas.
    # 129 y=31–36 <-> 90 y=7–12. O corredor 94.52 ocupa y=15–22.
    shift(NORTH, ROUTE, 3, -4, -24)
    shift(ROUTE, NORTH, 4, 4, 24)
    layout = game.layouts[game.lids[NORTH]]
    link = game.layouts[game.lids[TURN]]
    if (unpack_from("<II", data, layout) != (8, 21) or any(data[GRID:GRID + 368])
            or GRID + 368 > 0x122C000):
        raise ValueError("Rever a reserva da curva")
    # Prolongar duas linhas sem deslocar o jogador nem criar mapas.
    start = pointer(data, layout + 12)
    buf[GRID:GRID + 336] = data[start:start + 336]
    buf[GRID + 336:GRID + 368] = pack("<16H", *([SEA] * 16))
    pack_into("<I", buf, layout + 4, 23)
    pack_into("<I", buf, layout + 12, ROM + GRID)
    # A grade de uma coluna estava com o banco de Kanto entre duas de Hoenn.
    buf[link + 8:link + 12] = data[layout + 8:layout + 12]
    buf[link + 16:link + 28] = data[layout + 16:layout + 28]
    at = pointer(data, link + 12)
    if unpack_from("<8H", data, at) != (0x1643,) + (0x112B,) * 6 + (0x1643,):
        raise ValueError("Faixa oeste inesperada")
    pack_into("<8H", buf, at, *([SEA] * 8))
    # O Atlas usa um índice por faixas de 32 casas. A extensão cabe na
    # mesma faixa (769..791) sem alcançar a entrada seguinte em y=798.
    atlas = pointer(data, 0x150060)
    if atlas != pointer(data, 0x1A594C) or atlas != pointer(data, 0x17B174):
        raise ValueError("Os leitores do Atlas não compartilham a grade")
    idx, = [i for i in range(atlas, atlas + 533*8, 8)
            if unpack_from("<HhhBB", data, i) == (0x5E19, 1024, 769, 8, 21)]
    buf[idx + 7] = 23
    return bytes(buf)


def plan(game, key):
    info, raw, *_ = game.layout(game.lids[key])
    w = info["width"]
    if key == NORTH:
        points = [(7, 21, REEF)] + [(x, 22, REEF) for x in range(8)]
    elif key == TURN:
        points = [(0, 0, REEF), (0, 7, REEF)]
    elif key == ROUTE:
        points = [(79, y, REEF) for y in range(4, 19)] + [(79, y, SEA) for y in range(24, 39)] + [(79, 39, REEF)]
    else:
        raise ValueError(key)
    rows = []
    for x, y, new in points:
        old, = unpack_from("<H", raw, 2 * (y * w + x))
        if old not in (SEA, REEF, 0x1570) or old == new:
            raise ValueError((key, x, y, old, new))
        rows.append((x, y, old, new))
    return rows


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    ref = json.loads((BASE / "manifest.json").read_bytes())
    for ed, data in source.items():
        if sha256(data).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError(f"Base incorreta em {ed}")
    ready = {ed: prepare(data) for ed, data in source.items()}
    game, hard = migrar.common(ready)
    report = ["mapa\tx\ty\tantes\tdepois\n"]
    with TemporaryDirectory() as tmp:
        editor, after = Path(tmp) / "editor", Path(tmp) / "final"
        before = Path(tmp) / "original"
        migrar.export(before, source)
        migrar.export(editor, ready)
        changes = set()
        for key in (NORTH, TURN, ROUTE):
            lid = game.lids[key]
            rows = plan(game, key)
            if not rows or rows != plan(hard, key):
                raise ValueError(key)
            common["edit"](editor, lid, game.names[key], rows)
            changes.add(f"data/layouts/J{lid}/map.bin")
            for x, y, old, new in rows:
                report.append(f"{key[0]}.{key[1]}\t{x}\t{y}\t{old:04X}\t{new:04X}\n")
        final = {ed: bytes(patch(data, editor, changes)) for ed, data in ready.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(output, source, final, migrar.differences(before, after), after)
    (output / "grade.tsv").write_text("".join(report))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
