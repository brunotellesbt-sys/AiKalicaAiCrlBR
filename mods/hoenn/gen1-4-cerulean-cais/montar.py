"""Cerulean Port, lado leste da Rota 25. Montagem sobre o par do #330."""
import json
from pathlib import Path
from runpy import run_path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
restored = run_path(str(HERE.parent / "gen1-4-water-path-original/montar.py"))
ports, island = restored["ports"], restored["island"]
common = ports["common"]
KEY, VIEW, CONTINUE = (37, 44), 0x47A400, 0x47A600
WATER, OUTER, ROCK = 0x112B, 0x152B, 0x1643


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells(game):
    w, h, grid = ports["grid"](game, KEY)
    if (w, h) != (72, 20) or game.lids[KEY] != 516:
        raise ValueError("Grade inesperada na Rota 25")
    edits = {}

    # Fechar a face externa da montanha até o canto sobre a água.
    for y in range(7):
        edits[71, y] = 0x475
    edits[71, 7] = 0x47D

    # Manter o acabamento sob a face da montanha, inclusive no limite da grade.
    edits[71, 8] = 0x16EB

    # Mar aberto, com uma só direção de ondas. Manter o casco sólido.
    for y in range(9, 20):
        for x in range(41, 72):
            old = grid[w*y+x]
            if old not in (0x1D0, 0x1D9, 0x152B, 0x112B, 0x112A):
                continue
            if y <= 13 and x < 62:  # lagos e jardim cercado
                continue
            rim = 17 if x < 62 or x == 70 else 18 if x < 70 else 15
            hull = 66 <= x <= 70 and 11 <= y <= 13
            # As pedras encostam no casco por cima e por baixo. À frente
            # da proa fica só o mar exterior, sem corredor para o jogador.
            if x == 41 and y == rim:
                word = 0x16EA
            elif x == 41 or (x == 62 and 12 <= y <= 13):
                word = 0x152A if y >= rim else 0x112A
            elif y == rim or (x == 71 and y in (9, 11, 16)) or (x >= 70 and y in (10, 14)):
                word = ROCK
            else:
                word = OUTER if y > rim or hull or x == 71 else WATER
            edits[x, y] = word
    return [(x, y, grid[w*y+x], v) for (x, y), v in edits.items() if grid[w*y+x] != v]


def window_code():
    with TemporaryDirectory() as temp:
        def tool(name, *args):
            subprocess.run(["arm-none-eabi-" + name, *args], cwd=temp, check=True)

        asm = (HERE.parent / "gen1-4-divisas-mar/canto.s").read_text()
        previous = 0x08000001 + island["VIEW"]
        (Path(temp) / "canto.s").write_text(asm.replace("0x084f3b51", hex(previous)))
        tool("gcc", "-mcpu=arm7tdmi", "-Os", "-mthumb", "-ffreestanding",
             "-c", HERE / "vista.c", "-o", "vista.o")
        tool("as", "canto.s", "-o", "canto.o")
        tool("ld", "-e", "corner", f"-Ttext={hex(0x08000000+VIEW)}",
             "canto.o", "vista.o", "-o", "vista.elf")
        tool("objcopy", "-O", "binary", "-j", ".text", "vista.elf", "vista.bin")
        return (Path(temp) / "vista.bin").read_bytes()


def shore_rocks(game, buf):
    """Combinar o acabamento e a pedra sem perder a água animada por baixo."""
    from struct import iter_unpack, pack_into, unpack_from
    from mapa import pointer, terrain, unpack_tiles

    raw = game.data
    bank = pointer(raw, game.layouts[516] + 20)
    source = pointer(raw, bank + 4)
    if bank != 0x10B8900 or source != 0x11A39E0:
        raise ValueError("Banco inesperado em Cerulean")
    first, art_at = 0x340, 0x1549000
    for lid, layout in game.layouts.items():
        if pointer(raw, layout + 20) != bank:
            continue
        _, _, grid, border, *_ = terrain(raw, layout)
        if any((v & 1023) in (0x2EA, 0x2EB) for v, in iter_unpack("<H", grid + border)):
            raise ValueError(f"Bloco ocupado em J{lid}")
        for i in (0, 1):
            tiles = game.resources[game.banks[lid, i][9:]][1]
            if any(first <= (v & 1023) < first + 4 for v, in iter_unpack("<H", tiles)):
                raise ValueError(f"Gráfico ocupado em J{lid}")

    primary = game.resources[game.banks[516, 0][9:]][0]
    art = bytearray(unpack_tiles(raw, source))
    offset = (first - 640) * 32
    if any(art[offset:offset+128]):
        raise ValueError("Gráficos de margem indisponíveis")
    # Os dois quadrantes compartilhados usam os tons da pedra na paleta da encosta.
    colors = {1: 6, 8: 1, 9: 3, 10: 4, 11: 8}
    for i, (edge, stone) in enumerate(((0xAC, 0x1E2), (0x9C, 0x1E4),
                                       (0x8E, 0x1E2), (0x8D, 0x1E3))):
        for j in range(64):
            shift = 4 * (j % 2)
            cliff = (primary[edge*32 + j//2] >> shift) & 15
            rock = (primary[stone*32 + j//2] >> shift) & 15
            if cliff and rock:
                raise ValueError("A pedra cobre a margem")
            art[offset + i*32 + j//2] |= (colors[rock] if rock else cliff) << shift

    lz77 = run_path(str(HERE.parent / "gen1-4-porto-celadon/montar.py"))["lz77"]
    packed = lz77(art)
    if len(packed) > 0x1000 or any(raw[art_at:art_at+len(packed)]):
        raise ValueError("Espaço ocupado em 0x1549000")
    buf[art_at:art_at+len(packed)] = packed
    pack_into("<I", buf, bank+4, 0x08000000 + art_at)
    if unpack_tiles(buf, art_at) != art:
        raise ValueError("Falha ao empacotar a margem")

    main = pointer(raw, game.layouts[516] + 16)
    floor = unpack_from("<4H", raw, pointer(raw, main+12) + 16*0x243)
    attr = unpack_from("<I", raw, pointer(raw, main+16) + 4*0x243)[0]
    for tile, top in ((0x2EA, (0x1340, 0x41E3, 0x1341, 0x41E5)),
                      (0x2EB, (0x1342, 0x1343, 0x41E4, 0x41E5))):
        block = pointer(raw, bank+12) + (tile-640)*16
        flags = pointer(raw, bank+16) + (tile-640)*4
        if any(raw[block:block+16] + raw[flags:flags+4]):
            raise ValueError("Metatile ocupado")
        pack_into("<8H", buf, block, *floor, *top)
        pack_into("<I", buf, flags, attr)


def prepare(raw):
    from campanha import Campaign

    buf = bytearray(raw)
    game = Campaign(raw)
    shore_rocks(game, buf)
    obj = game.map(KEY)["object_events"]
    (index,) = [i for i, ev in enumerate(obj) if ev["journey_local_id"] == 14]
    ship = obj[index]
    if (ship["graphics_id"], ship["movement_type"], ship["x"], ship["y"]) != (
        "OBJ_EVENT_GFX_344", "MOVEMENT_TYPE_9", 68, 13
    ):
        raise ValueError("O barco de Cerulean mudou")
    # FACE_RIGHT usa o quadro espelhado nativo. Não mudar o gráfico compartilhado.
    buf[game.offsets[KEY, "object_events"][index] + 9] = 10
    hook = run_path(str(HERE.parent / "gen1-4-praias/hooks.py"))["compile_hook"]
    call = common["call"]
    for site, old, address, end, code in (
        (island["coast"]["SITE"], island["VIEW"], VIEW, CONTINUE, window_code()),
        (restored["SITE"], restored["CODE"], CONTINUE, restored["CODE"],
         hook(0, restored["CODE"], HERE / "continuar.c")),
    ):
        if (raw[site:site+4] != call(old, site) or address+len(code) > end
                or any(raw[address:end])):
            raise ValueError(f"Reserva de código incompatível em {address:#x}")
        buf[address:address+len(code)] = code
        buf[site:site+4] = call(address, site)
    return bytes(buf)


def build(base, output):
    from campanha import Campaign
    from aplicar_edicoes import patch
    from hashlib import sha256
    import migrar

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-praia-dewford/manifest.json").read_bytes())
    for ed, raw in source.items():
        if sha256(raw).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #330")
    prepared = {ed: prepare(raw) for ed, raw in source.items()}
    game = Campaign(prepared["Normal"])
    edits = cells(game)
    if edits != cells(Campaign(prepared["Hard"])):
        raise ValueError("As edições divergem em Cerulean Port")
    with TemporaryDirectory() as tmp:
        before, current, editor, after = [Path(tmp) / part for part in ("330", "base", "editor", "final")]
        migrar.export(before, source)
        migrar.export(current, prepared)
        shutil.copytree(current, editor)
        common["edit"](editor, game.lids[KEY], game.names[KEY], edits)
        files = migrar.differences(current, editor)
        if files != {"data/layouts/J516/map.bin"}:
            raise ValueError(files)
        final = {ed: patch(raw, editor, files) for ed, raw in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        paths = migrar.differences(before, after)
        bank = "data/tilesets/secondary/s10b8960x10b8900/"
        pieces = {bank + name for name in ("metatiles.bin", "metatile_attributes.bin", "tiles.png")}
        if paths != files | pieces | {"data/maps/Route25_Frlg/map.json"}:
            raise ValueError(paths)
        migrar.save_pair(output, source, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
