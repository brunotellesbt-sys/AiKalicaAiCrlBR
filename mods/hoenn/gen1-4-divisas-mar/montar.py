"""Contorno de Five Isle Meadow e continuidade nas junções do mar."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import pack
from tempfile import TemporaryDirectory
import json, re, shutil, subprocess, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
bands = run_path(str(HERE / "faixas.py"))["bands"]
CODE, TABLE, END = 0x479A00, 0x479B00, 0x47A200
SITE, PREVIOUS = 0x151786, 0x4F3B50
ISLAND = ((37, 52), (37, 53))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def compile_hook():
    with TemporaryDirectory() as folder:

        def tool(cmd, *args):
            subprocess.run(["arm-none-eabi-" + cmd, *args], cwd=folder, check=True)

        tool(
            "gcc",
            "-mcpu=arm7tdmi",
            "-Os",
            "-mthumb",
            "-ffreestanding",
            f"-DTABLE={0x08000000+TABLE}",
            "-c",
            HERE / "orla.c",
            "-o",
            "orla.o",
        )
        tool("as", HERE / "canto.s", "-o", "canto.o")
        tool(
            "ld",
            "-e",
            "corner",
            f"-Ttext={hex(0x08000000+CODE)}",
            "canto.o",
            "orla.o",
            "-o",
            "orla.elf",
        )
        tool("objcopy", "-O", "binary", "-j", ".text", "orla.elf", "orla.bin")
        return (Path(folder) / "orla.bin").read_bytes()


def adapt(data, points):
    code = compile_hook()
    cells = pack("<I", len(points)) + b"".join(
        pack("<4B", y + 7, x + 7, n, g) for (g, n), x, y in sorted(points)
    )
    if any(data[CODE:END]) or CODE + len(code) > TABLE or TABLE + len(cells) > END:
        raise ValueError("Espaço da borda insuficiente")
    call = common["call"]
    if data[SITE : SITE + 4] != call(PREVIOUS, SITE):
        raise ValueError("A projeção da Rota 114 mudou")
    data[SITE : SITE + 4] = call(CODE, SITE)
    data[CODE : CODE + len(code)] = code
    data[TABLE : TABLE + len(cells)] = cells


def border(editor, game, k):
    from testar import execute

    name = game.names[k]
    target = editor / f"data/layouts/J{game.lids[k]}/border.bin"
    if target.read_bytes() != pack("<H", 0x1D9) * 4:
        raise ValueError(f"Borda de {name} divergente")
    cfg = editor / "porymap.user.cfg"
    old = cfg.read_bytes()
    js = editor / "borda.js"
    try:
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=borda.js:1\n"
        )
        script = (HERE.parent / "gen1-4-encosta/borda.js").read_text()
        js.write_text(
            "const width=2, height=2, cells=Array(4).fill(0x1643);\n"
            + script.replace("TwoIsland_Frlg", name)
        )
        with TemporaryDirectory() as temp:
            execute("porymap", Path(temp), editor, "BORDA_OK")
            result = re.findall(r"BORDA ([0-9,]+)", (Path(temp) / "log").read_text())
    finally:
        cfg.write_bytes(old)
        js.unlink(missing_ok=True)
    ids = [int(v) for row in result for v in row.split(",")]
    if ids != [0x243] * 4:
        raise ValueError(result)
    # A API de bordas do Porymap fornece somente os dez bits gráficos.
    target.write_bytes(pack("<4H", *(0x1400 | v for v in ids)))
    return target.relative_to(editor).as_posix()


def build(base, out):
    import migrar
    from campanha import Campaign
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-mart-pallet/manifest.json").read_bytes())
    if any(sha256(r).hexdigest() != ref[ed]["rom_sha256"] for ed, r in source.items()):
        raise ValueError("Usar a dupla do PR 315")
    game = Campaign(source["Normal"])
    with TemporaryDirectory() as tmp:
        before, editor, after = [Path(tmp) / s for s in ("antes", "editor", "depois")]
        migrar.export(before, source)
        shutil.copytree(before, editor)
        changes = {border(editor, game, k) for k in ISLAND}
        if migrar.differences(before, editor) != changes:
            raise ValueError("Edição fora das bordas")
        final = {}
        for ed, raw in source.items():
            buf = bytearray(patch(raw, editor, changes))
            points = bands(Campaign(buf))
            print(
                ed, len(points), "projeções em", len({k for k, x, y in points}), "mapas"
            )
            adapt(buf, points)
            final[ed] = bytes(buf)
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, changes, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
