"""Aplicar uma lista de células pela API do Porymap, inclusive sem desktop."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path
from struct import pack_into, unpack_from

from projeto import GRID
from testar import execute


def edit(source, target, changes, binary="porymap"):
    source = source.resolve()
    if target.exists() or source in target.resolve().parents:
        raise ValueError("Use uma pasta de saída nova fora da origem")
    (layout,) = json.loads((source / "data/layouts/layouts.json").read_bytes())[
        "layouts"
    ]
    width, height = layout["width"], layout["height"]
    grid = bytearray((source / GRID).read_bytes())
    if (
        len(grid) != 2 * width * height
        or layout["blockdata_filepath"] != GRID.as_posix()
    ):
        raise ValueError("Use a oficina de mapa único")
    seen = set()
    commands = []
    for entry in changes:
        x, y, old, new = (entry[k] for k in ("x", "y", "antes", "depois"))
        if any(type(i) is not int for i in (x, y, old, new)) or not (
            0 <= x < width and 0 <= y < height and 0 <= new <= 65535
        ):
            raise ValueError("Coordenada ou bloco inválido")
        pos = 2 * (x + y * width)
        if pos in seen or unpack_from("<H", grid, pos)[0] != old:
            raise ValueError(f"Posição repetida ou valor antigo divergente em {x},{y}")
        seen.add(pos)
        commands.append([x, y, old, new])
    if not commands:
        raise ValueError("Lista de alterações vazia")
    with tempfile.TemporaryDirectory(prefix="pory-editar-") as name:
        root = Path(name)
        project = root / "copia"
        shutil.copytree(source, project)
        (project / "porymap.user.cfg").write_text(
            "recent_map_or_layout=Oficina\nuse_encounter_json=0\ncustom_scripts=editar.js:1\n"
        )
        (project / "editar.js").write_text(
            "const changes = "
            + json.dumps(commands)
            + ";\n"
            + """
export function onMapOpened(name) {
    if (name !== "Oficina") return;
    for (const [x,y,old,value] of changes) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Origem divergente");
        map.setBlock(x,y,value,false,false);
        utility.log("CELULA " + x + " " + y + " " + map.getBlock(x,y).rawValue);
    }
    utility.log("EDICAO_OK");
}
"""
        )
        execute(binary, root, project, "EDICAO_OK")
        log = next((root / "data").rglob("porymap.log")).read_text()
        lines = [
            line.split("CELULA ", 1)[1]
            for line in log.splitlines()
            if "CELULA " in line
        ]
        for line, (x, y, _, expected) in zip(lines, commands, strict=True):
            u, v, value = map(int, line.split())
            if (u, v, value) != (x, y, expected):
                raise ValueError("Resultado inesperado do editor")
            pack_into("<H", grid, 2 * (u + v * width), value)
    shutil.copytree(source, target)
    (target / GRID).write_bytes(grid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", type=Path)
    parser.add_argument("lista", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    edit(args.origem, args.saida, json.loads(args.lista.read_bytes())["alteracoes"])
