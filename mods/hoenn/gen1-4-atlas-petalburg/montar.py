"""Montar o Atlas e abrir a passagem direta de Petalburg Coast no Porymap."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-wally"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CODE = 0x4EAE00
# Grupo, mapa, primeira coluna de água, primeira e última linhas.
CHANNEL = ((93, 93, 15, 23, 31), (94, 16, 7, 0, 6), (94, 28, 9, 0, 7))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble(folder):
    obj, out = folder / "canal.o", folder / "canal.bin"
    subprocess.run(["arm-none-eabi-as", HERE / "canal.s", "-o", obj], check=True)
    subprocess.run(
        ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out], check=True
    )
    return out.read_bytes()


def inlet(game, editor):
    files = set()
    for g, n, x, y0, y1 in CHANNEL:
        lid = game.lids[g, n]
        path = f"data/layouts/J{lid}/map.bin"
        raw = (editor / path).read_bytes()
        width = 32 if g == 93 else 24
        rows = []
        for y in range(y0, y1 + 1):
            for col in range(x - 1, x + 6):
                (old,) = unpack_from("<H", raw, 2 * (y * width + col))
                value = 0x1170 if x <= col < x + 5 else 0x15F9
                assert old in (0x1170, 0x15F9)
                if old != value:
                    rows.append((col, y, old, value))
        common["edit"](editor, lid, game.names[g, n], rows)
        files.add(path)
    return files


def paint(rom, code, draw):
    buf = bytearray(rom)
    if len(code) > 0x200 or any(buf[CODE : CODE + len(code)]):
        raise ValueError("Reserva do canal em uso")
    buf[CODE : CODE + len(code)] = code
    call = common["call"]
    for site, old, new in ((0x46E010, 0x46E094, CODE), (0x46E036, 0x46E480, CODE + 32)):
        assert buf[site : site + 4] == call(old, site)
        buf[site : site + 4] = call(new, site)
    draw(buf)
    return bytes(buf)


def build(base, output):
    sys.path[:0] = [str(ROOT / "tools/porymap"), str(ROOT / "tools/hoenn")]
    from campanha import Campaign
    from aplicar_edicoes import patch
    from atlas_journey import atlas_files, chart
    import migrar

    source = migrar.pair(base)
    meta = json.loads((BASE / "manifest.json").read_bytes())
    for ed, rom in source.items():
        if sha256(rom).hexdigest() != meta[ed]["rom_sha256"]:
            raise ValueError("Usar o par da etapa de Fallarbor e Wally")
    draw = run_path(str(HERE / "simbolos.py"))["redraw"]
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        editor, final = root / "editor", root / "final"
        code = assemble(root)
        migrar.export(editor, source)
        changed = inlet(Campaign(source["Normal"]), editor)
        result = {
            ed: paint(patch(raw, editor, changed), code, draw)
            for ed, raw in source.items()
        }
        migrar.export(final, result)
        for file in changed:
            assert (editor / file).read_bytes() == (final / file).read_bytes()
        migrar.save_pair(
            output, source, result, changed | atlas_files(1) | atlas_files(2), final
        )
        preview = chart(result["Normal"])
        (output / "atlas.png").write_bytes(preview)
        manifest = output / "montagem/manifest.json"
        report = json.loads(manifest.read_bytes())
        for ed in result:
            report[ed]["atlas_sha256"] = sha256(preview).hexdigest()
        manifest.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
