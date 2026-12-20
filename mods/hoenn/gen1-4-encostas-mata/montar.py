"""Aplicar a margem do J1837 no Porymap e nas duas edições da Gen 1–4."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copytree
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "gen1-4-margens-naturais"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
ROUTE, LAYOUT = (96, 12), 1837


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def cells(game):
    return run_path(str(HERE / "relevo.py"))["forest"](game)


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools" / k) for k in ("porymap", "hoenn")]
    import migrar
    from aplicar_edicoes import patch

    art = run_path(str(HERE / "relevo.py"))
    previous = run_path(str(PREVIOUS / "montar.py"))
    manifest = json.loads((PREVIOUS / "manifest.json").read_bytes())
    raw = migrar.pair(base)
    for ed, rom in raw.items():
        if sha256(rom).hexdigest() != manifest[ed]["rom_sha256"]:
            raise ValueError(f"Base diferente do #310 em {ed}")
    with TemporaryDirectory() as temp:
        original, ref, folder, rebuilt = [
            Path(temp) / name for name in ("original", "bancos", "porymap", "relido")
        ]
        migrar.export(original, raw)
        migrar.check_archive(original, base / migrar.ARCHIVE.name)
        game, hard = migrar.common(raw)
        rows = cells(game)
        if rows != cells(hard):
            raise ValueError("Margens divergentes entre edições")
        art["check_slots"](game)
        prepared = {ed: art["bank"](rom) for ed, rom in raw.items()}
        migrar.export(ref, prepared)
        copytree(ref, folder)
        common["edit"](folder, LAYOUT, game.names[ROUTE], rows)
        changes = migrar.differences(ref, folder)
        if changes != {"data/layouts/J1837/map.bin"}:
            raise ValueError(changes)
        tables = run_path(str(HERE.parent / "gen1-4-mar-aberto/montar.py"))["tables"]
        # O primeiro par publicado no PR (22ae8ed) também pode ter
        # deixado a janela da mata no save. Só trocar IDs daquela janela.
        early = {
            (27, 73): 0x1239,
            (31, 73): 0x533,
            (32, 73): 0x1632,
            (28, 74): 0x40F,
            (31, 74): 0x401,
            (32, 74): 0x634,
            (27, 75): 0x63E,
            (28, 75): 0x63F,
            (31, 75): 0x40F,
            (32, 75): 0x40E,
        }
        restore = [(x, y, early[x, y], new) for x, y, _, new in rows if (x, y) in early]
        if len(restore) != len(early):
            raise ValueError("Janela do primeiro par do #311 divergente")
        additions = [tables({ROUTE: group}, game) for group in (rows, restore)]
        final = {}
        for ed, rom in prepared.items():
            data = bytearray(patch(rom, folder, changes))
            view = previous["VIEW"]
            for extra in additions:
                table = previous["extend_view"](data, extra)
                data[view : view + len(table)] = table
            final[ed] = bytes(data)
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Divergência entre Porymap e ROMs")
        migrar.save_pair(
            out, raw, final, migrar.differences(original, rebuilt), rebuilt
        )


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
