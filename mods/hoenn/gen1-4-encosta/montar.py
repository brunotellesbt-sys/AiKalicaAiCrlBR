"""Construir a borda marítima de Two Island sobre as praias do PR #303."""

from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from struct import pack, pack_into, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
grade = run_path(str(HERE / "grade.py"))
BORDER, LAYOUT, W, H = (grade[k] for k in ("BORDER", "LAYOUT", "W", "H"))
EDGE = "data/layouts/J633/border.bin"


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def hook(tmp):
    obj, out = tmp / "borda.o", tmp / "borda.bin"
    subprocess.run(
        [
            "arm-none-eabi-as",
            "--defsym",
            f"BORDA={0x8000000 + BORDER}",
            HERE / "borda.s",
            "-o",
            obj,
        ],
        check=True,
    )
    subprocess.run(
        ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out], check=True
    )
    return out.read_bytes()


def prepare(data, code):
    from mapa import pointer

    buf = bytearray(data)
    primary = pointer(buf, LAYOUT + 16)
    secondary = pointer(buf, LAYOUT + 20)
    tiles = pointer(buf, primary + 12)
    attrs = pointer(buf, primary + 16)

    def pieces(i):
        return unpack_from("<8H", buf, tiles + i * 16)

    # Manter a água animada sob a rocha. Na última célula de Surf, o
    # acabamento usa os mesmos atributos do bloco anteriormente navegável.
    for i, tile in enumerate((0x78, 0x79, 0x7A, 0x70, 0x278)):
        slot = grade["LEFT"] + i - 640
        dest = pointer(buf, secondary + 12) + 16 * slot
        attr = pointer(buf, secondary + 16) + 4 * slot
        if any(buf[dest : dest + 16]) or any(buf[attr : attr + 4]):
            raise ValueError("Metatile em uso")
        pack_into("<8H", buf, dest, *pieces(0x12B)[:4], *pieces(tile)[4:])
        src = attrs + 4 * (0x12C if tile == 0x278 else tile)
        buf[attr : attr + 4] = buf[src : src + 4]

    if any(buf[BORDER : BORDER + 2 * W * H]) or buf[LAYOUT + 24 : LAYOUT + 27] != bytes(
        (1, 2, 2)
    ):
        raise ValueError("Reserva ou dimensões de J633 mudaram")
    pack_into("<I", buf, LAYOUT + 8, BORDER + 0x8000000)
    pack_into("<BB", buf, LAYOUT + 25, W, H)
    pack_into("<H", buf, BORDER, 0x1643)
    start = 0x477C00
    if (
        buf[start + 0x2E : start + 0x34] != bytes.fromhex("01d009bc7047")
        or len(code) != 0x64
        or any(buf[start + 0x58 : start + 0x64])
    ):
        raise ValueError("Filtro de mar aberto divergente")
    buf[start + 0x2E : start + 0x30] = code[0x2E:0x30]
    buf[start + 0x58 : start + 0x64] = code[0x58:0x64]
    return bytes(buf)


def border(project):
    from testar import execute

    cells = grade["coast"]()
    cfg = project / "porymap.user.cfg"
    original = cfg.read_bytes()
    js = project / "borda.js"
    try:
        cfg.write_text(
            "recent_map_or_layout=TwoIsland_Frlg\nuse_encounter_json=1\ncustom_scripts=borda.js:1\n"
        )
        js.write_text(
            f"const width={W}, height={H}, cells={json.dumps(cells)};\n"
            + (HERE / "borda.js").read_text()
        )
        with TemporaryDirectory() as tmp:
            execute("porymap", Path(tmp), project, "BORDA_OK")
            lines = re.findall(r"BORDA ([0-9,]+)", (Path(tmp) / "log").read_text())
    finally:
        js.unlink(missing_ok=True)
        cfg.write_bytes(original)
    result = [int(n) for line in lines for n in line.split(",")]
    if result != [i & 1023 for i in cells]:
        raise ValueError("Leitura da borda pelo Porymap divergente")
    # A API de borda do editor transfere apenas o ID gráfico.
    result[0] = cells[0]
    (project / EDGE).write_bytes(pack(f"<{W * H}H", *result))


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
    from campanha import Campaign
    from aplicar_edicoes import patch
    import migrar

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-praias-ilhotas/manifest.json").read_bytes())
    for ed, raw in source.items():
        if sha256(raw).hexdigest() != ref[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #303")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        editor, final = root / "editor", root / "final"
        code = hook(root)
        prepared = {ed: prepare(raw, code) for ed, raw in source.items()}
        game = Campaign(prepared["Normal"])
        assert game.layouts[633] == LAYOUT and game.lids[37, 13] == 633
        migrar.export(editor, prepared)
        border(editor)
        changes = {EDGE}
        for key, rows in grade["edits"]().items():
            lid = game.lids[key]
            common["edit"](editor, lid, game.names[key], rows)
            changes.add(f"data/layouts/J{lid}/map.bin")
        result = {ed: patch(raw, editor, changes) for ed, raw in prepared.items()}
        migrar.export(final, result)
        if migrar.differences(final, editor):
            raise ValueError("O projeto não coincide com as ROMs")
        bank = game.banks[633, 1][9:].lower()
        changes.add("data/layouts/layouts.json")
        for name in ("metatiles.bin", "metatile_attributes.bin"):
            changes.add(f"data/tilesets/secondary/{bank}/{name}")
        migrar.save_pair(out, source, result, changes, final)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
