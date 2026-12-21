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
            if y == rim or (x == 71 and y in (9, 10, 16)):
                word = ROCK
            elif x == 41 or (x == 62 and 12 <= y <= 13):
                word = 0x152A if y > rim else 0x112A
            else:
                word = OUTER if y > rim or hull else WATER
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


def prepare(raw):
    from campanha import Campaign

    buf = bytearray(raw)
    game = Campaign(raw)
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
        if paths != files | {"data/maps/Route25_Frlg/map.json"}:
            raise ValueError(paths)
        migrar.save_pair(output, source, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
