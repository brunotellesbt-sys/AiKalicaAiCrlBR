"""Completar a mata entre Granite Cave e Dewford na Gen 1–4."""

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
sys.path[:0] = [str(ROOT / "tools" / name) for name in ("porymap", "hoenn")]
from campanha import Campaign

common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
BASE = HERE.parent / "gen1-4-dewford-praia/manifest.json"
ROUTE = (0, 21)
OCEAN, START, END = 0x477CF0, 0x477E20, 0x477F00
SITES = (0x477C3E, 0x477CD4)
CELL = (59, 19, 0x1570, 0x0639)


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def assemble(layout):
    with TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "arm-none-eabi-as",
                "--defsym",
                f"INICIO={START - OCEAN}",
                "--defsym",
                f"ROTA106={0x08000000 + layout}",
                HERE / "mata.s",
                "-o",
                "mata.o",
            ],
            cwd=tmp,
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", "mata.o", "mata.bin"],
            cwd=tmp,
            check=True,
        )
        return (Path(tmp) / "mata.bin").read_bytes()[START - OCEAN :]


def background(game):
    # A consulta direta e a projeção do Atlas usam o mesmo filtro de mar.
    # Manter o filtro original em toda a área fora deste recorte.
    data = bytearray(game.data)
    layout = game.layouts[22]
    if (
        game.lids[ROUTE] != 22
        or [k for k, lid in game.lids.items() if lid == 22] != [ROUTE]
        or unpack_from("<II", data, layout) != (80, 20)
    ):
        raise ValueError("Conferir o layout da Rota 106")
    code = assemble(layout)
    if not 0 < len(code) <= END - START or any(data[START:END]):
        raise ValueError("Reserva antes da Sea31 ocupada")
    for site in SITES:
        if data[site : site + 4] != common["call"](OCEAN, site):
            raise ValueError(f"Filtro de mar alterado em {site:#x}")
        data[site : site + 4] = common["call"](START, site)
    data[START : START + len(code)] = code
    return bytes(data)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    previous = json.loads(BASE.read_bytes())
    for ed, data in raw.items():
        if sha256(data).hexdigest() != previous[ed]["rom_sha256"]:
            raise ValueError("Usar o par do PR #358")
    with TemporaryDirectory() as tmp:
        before, folder, after = [Path(tmp) / n for n in ("base", "editor", "final")]
        migrar.export(before, raw)
        migrar.check_archive(before, base / migrar.ARCHIVE.name)
        game = Campaign(raw["Normal"])
        name = game.names[ROUTE]
        prepared = {ed: background(Campaign(data)) for ed, data in raw.items()}
        migrar.export(folder, prepared)
        common["edit"](folder, 22, name, [CELL])
        paths = {"data/layouts/J22/map.bin"}
        if set(migrar.differences(before, folder)) != paths:
            raise ValueError("Alteração fora de J22")
        final = {ed: patch(data, folder, paths) for ed, data in prepared.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, folder):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, paths, after)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
