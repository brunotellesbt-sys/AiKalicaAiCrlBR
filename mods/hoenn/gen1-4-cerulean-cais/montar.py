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
# Bordas nativas da Rota 25 com o fundo de mar aberto. Os IDs originais
# continuam disponíveis para os lagos e os demais mapas do banco.
SHORES = {0x123: 0x31F, 0x12A: 0x320, 0x12C: 0x321, 0x130: 0x322,
          0x131: 0x323, 0x121: 0x324, 0x122: 0x325, 0x120: 0x326}
FENCE_END = 0x327
# Curvas de 8 × 8 na paleta da encosta. Zero deixa passar a onda do fundo.
CURVES = (
    ("0000edcb", "0000eedc", "00000eed", "00000000",
     "00000000", "00000000", "00000000", "00000000"),
    ("cddcbaaa", "eddddeba", "dddddddc", "dddedddc",
     "0edddccc", "00eddcbe", "000ebccb", "0000bbba"),
    ("fffcdecc", "fbcbeded", "cceedddd", "bdeeeddd",
     "deeeed00", "ceeee000", "deee0000", "ddce0000"),
)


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

    # O braço de água atrás do telhado toca a rocha acima e a grama à esquerda.
    edits[62, 3] = 0x1000 | SHORES[0x120]
    for y in (4, 5):
        for x in (63, 64):
            edits[x, y] = (grid[w*y+x] & ~1023) | (WATER & 1023)

    edits[61, 13] = 0x400 | FENCE_END
    # Preservar elevação e colisões. Não atingir os dois lagos do jardim.
    for left, top, right, bottom in ((62, 3, 65, 5), (68, 7, 70, 8),
                                    (62, 12, 62, 13), (41, 14, 62, 19)):
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                word = edits.get((x, y), grid[w*y+x])
                if (tile := word & 1023) in SHORES:
                    edits[x, y] = (word & ~1023) | SHORES[tile]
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
    used = 4 + len(CURVES)
    for lid, layout in game.layouts.items():
        if pointer(raw, layout + 20) != bank:
            continue
        _, _, grid, border, *_ = terrain(raw, layout)
        if any((v & 1023) in (0x2EA, 0x2EB) for v, in iter_unpack("<H", grid + border)):
            raise ValueError(f"Bloco ocupado em J{lid}")
        for i in (0, 1):
            tiles = game.resources[game.banks[lid, i][9:]][1]
            if any(first <= (v & 1023) < first + used for v, in iter_unpack("<H", tiles)):
                raise ValueError(f"Gráfico ocupado em J{lid}")

    primary = game.resources[game.banks[516, 0][9:]][0]
    art = bytearray(unpack_tiles(raw, source))
    offset = (first - 640) * 32
    if any(art[offset:offset+32*used]):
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

    for i, pixels in enumerate(CURVES, 4):
        chip = bytes.fromhex("".join(pixels))
        pos = offset + 32*i
        art[pos:pos+32] = bytes((b >> 4) | ((b & 15) << 4) for b in chip)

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


def shore_water(game, buf):
    """Prolongar o banco sem sobrescrever os blocos que o editor já oferece."""
    from struct import pack_into
    from mapa import pointer

    layout = game.layouts[516]
    main = pointer(buf, pointer(buf, layout + 16) + 12)
    bank = pointer(buf, layout + 20)
    blocks, flags = pointer(buf, bank + 12), pointer(buf, bank + 16)
    if (blocks, flags, game.limits[516][2]) != (0x11004D0, 0x1100254, 159):
        raise ValueError("Banco da Rota 25 incompatível")
    start, attrs = 0x154A000, 0x154AB00
    count = FENCE_END - 640 + 1
    if start + count*16 > attrs or any(buf[start:attrs+count*4]):
        raise ValueError("Sem espaço para os contornos do porto")
    buf[start:start+159*16] = buf[blocks:blocks+159*16]
    buf[attrs:attrs+159*4] = buf[flags:flags+159*4]
    pack_into("<II", buf, bank + 12, 0x08000000 + start, 0x08000000 + attrs)
    sea = main + 16*(WATER & 1023)
    primary_flags = pointer(buf, pointer(buf, layout + 16) + 16)
    for origin, dest in SHORES.items():
        index = dest - 640
        edge = main + 16*origin
        at = start + 16*index
        buf[at:at+16] = buf[sea:sea+8] + buf[edge+8:edge+16]
        behavior = primary_flags + 4*origin
        buf[attrs+4*index:attrs+4*index+4] = buf[behavior:behavior+4]

    def corner(tile, quadrant, graphic):
        pack_into("<H", buf, start + 16*(tile-640) + 8 + quadrant*2, graphic)

    corner(SHORES[0x130], 1, 0x1344)
    corner(SHORES[0x131], 0, 0x1744)
    corner(SHORES[0x121], 1, 0x1345)
    corner(SHORES[0x120], 0, 0x1346)

    # A quina de grama sob a última estaca acompanha a curva da água.
    at = start + 16*(FENCE_END-640)
    buf[at:at+16] = buf[main+16*0xF7:main+16*0xF8]
    corner(FENCE_END, 3, 0x18BF)
    pos = attrs + 4*(FENCE_END-640)
    buf[pos:pos+4] = buf[primary_flags+4*0xF7:primary_flags+4*0xF8]

    # O Porymap mede bancos realocados pelo último ID usado no mapa.
    # Instalar a quina da cerca junto com o banco para exportá-lo inteiro.
    pack_into("<H", buf, pointer(buf, layout + 12) + 2*(13*72+61), 0x400 | FENCE_END)


def prepare(raw):
    from campanha import Campaign

    buf = bytearray(raw)
    game = Campaign(raw)
    shore_rocks(game, buf)
    shore_water(game, buf)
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
