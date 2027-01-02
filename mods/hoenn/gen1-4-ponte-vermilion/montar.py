"""Restaurar em J486 o limite e a continuação do cais anteriores ao #404."""

import csv
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-fuchsia-seafoam/manifest.json"
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
CITY = (37, 5)
RESUME = 0x51ED88


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def changes(game):
    # Inverter somente as edições do #404 ao sul de Vermilion. A abertura
    # da Rota 6, na mesma grade, e as demais áreas continuam na versão atual.
    if game.lids[CITY] != 486 or list(game.lids.values()).count(486) != 1:
        raise ValueError("Conferir o layout exclusivo de Vermilion")
    layout, data, *_ = game.layout(486)
    if (layout["width"], layout["height"]) != (48, 40):
        raise ValueError("Dimensões de Vermilion divergentes")
    rows = []
    with (HERE.parent / "gen1-4-surf-403/grade.tsv").open() as f:
        for edit in csv.DictReader(f, delimiter="\t"):
            x, y = int(edit["x"]), int(edit["y"])
            if edit["mapa"] != "37.5" or y < 33:
                continue
            old, new = int(edit["depois"], 16), int(edit["antes"], 16)
            if unpack_from("<H", data, 2 * (y * 48 + x))[0] != old:
                raise ValueError(f"Revisar mudança posterior em J486 ({x},{y})")
            rows.append((x, y, old, new))
    return rows


def resume(rom):
    # No #404 só havia retorno ao norte sobre um obstáculo. A água abaixo
    # dos faróis voltou a ser cenário. Restabelecer a verificação do #308
    # para todo save em Surf nas linhas 33 a 38, inclusive sobre a ponte.
    if rom[RESUME:RESUME + 4] != bytes.fromhex("d1f7f0f8"):
        raise ValueError("Rotina de Continue mudou")
    return rom[:RESUME] + bytes.fromhex("6288212a") + rom[RESUME + 4:]


def build(base, out):
    sys.path[:0] = [str(ROOT / "tools" / n) for n in ("porymap", "hoenn")]
    import migrar
    from aplicar_edicoes import patch

    raw = migrar.pair(base)
    manifest = json.loads(BASE.read_bytes())
    for ed, data in raw.items():
        if sha256(data).hexdigest() != manifest[ed]["rom_sha256"]:
            raise ValueError(f"Base divergente para {ed}")
    game, other = migrar.common(raw)
    rows = changes(game)
    if not rows or rows != changes(other):
        raise ValueError("Alterações diferentes entre as edições")
    with TemporaryDirectory() as tmp:
        editor, after = (Path(tmp) / n for n in ("editor", "depois"))
        migrar.export(editor, raw)
        migrar.check_archive(editor, base / migrar.ARCHIVE.name)
        common["edit"](editor, 486, game.names[CITY], rows)
        paths = {"data/layouts/J486/map.bin"}
        final = {ed: resume(patch(data, editor, paths)) for ed, data in raw.items()}
        migrar.export(after, final)
        if diff := migrar.differences(after, editor):
            raise ValueError(diff)
        migrar.save_pair(out, raw, final, paths, after)
        (out / "montagem/grade.tsv").write_text(
            "mapa\tx\ty\tantes\tdepois\n" +
            "".join(f"37.5\t{x}\t{y}\t{a:04X}\t{b:04X}\n" for x, y, a, b in rows)
        )


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
