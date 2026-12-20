"""Usar água com a mesma paleta na Ilha 5 e na vista a partir de Sea 300."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def build(base, out):
    import migrar
    from aplicar_edicoes import patch

    source = migrar.pair(base)
    ref = json.loads((HERE.parent / "gen1-4-porto-ilha/manifest.json").read_bytes())
    if any(
        sha256(data).hexdigest() != ref[ed]["rom_sha256"] for ed, data in source.items()
    ):
        raise ValueError("Usar as ROMs do PR #322")

    # A vista de Sea 300 reutiliza os IDs da ilha. Só 0x12B usa a paleta
    # da água aberta nos dois bancos. Manter a altura e a colisão originais.
    rows = [(0, y, 0x11D9, 0x112B) for y in range(16, 20)]
    with TemporaryDirectory() as tmp:
        editor, check = Path(tmp) / "editor", Path(tmp) / "leitura"
        migrar.export(editor, source)
        common["edit"](editor, 636, "FiveIsland_Frlg", rows)
        changes = {"data/layouts/J636/map.bin"}
        final = {ed: patch(data, editor, changes) for ed, data in source.items()}
        migrar.export(check, final)
        if diff := migrar.differences(check, editor):
            raise ValueError(diff)
        migrar.save_pair(out, source, final, changes, check)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
