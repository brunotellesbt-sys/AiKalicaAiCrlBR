"""Editar a malha no Porymap 6.3.1, lendo cada palavra devolvida pela API."""

import gzip
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from struct import unpack_from

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/porymap"))
from migrar import pair, export
from testar import execute


def edit(base, out, patch, plan):
    roms = {ed: patch(data, ed)[0] for ed, data in pair(base).items()}
    edits = {}
    with TemporaryDirectory() as folder:
        root = Path(folder)
        project = root / "projeto"
        export(project, roms)
        for lid, name, width, height, fn in [
            (487, "CeladonCity_Frlg", 60, 40, "celadon"),
            (486, "VermilionCity_Frlg", 48, 40, "vermilion"),
            (1836, "JourneyCeladonChannel", plan["W"], plan["H"], "channel"),
        ]:
            folder = root / name
            folder.mkdir()
            path = project / f"data/layouts/J{lid}/map.bin"
            data = path.read_bytes()
            before = [list(unpack_from(f"<{width}H", data, 2 * width * y)) for y in range(height)]
            after = [row[:] for row in before]
            if lid == 1836:
                after = plan[fn]()
            else:
                plan[fn](after)
            changes = [
                [x, y, v, after[y][x]]
                for y, row in enumerate(before)
                for x, v in enumerate(row)
                if v != after[y][x]
            ]
            (project / "porymap.user.cfg").write_text(
                f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=editar.js:1\n"
            )
            (project / "editar.js").write_text(
                "const changes = "
                + json.dumps(changes)
                + ";\nconst target = "
                + json.dumps(name)
                + """;
export function onMapOpened(name) {
    if (name !== target) return;
    for (const [x,y,old,value] of changes) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Origem divergente");
        map.setBlock(x,y,value,false,false);
        utility.log("CELULA " + x + " " + y + " " + map.getBlock(x,y).rawValue);
    }
    utility.log("EDICAO_OK");
}
"""
            )
            execute("porymap", folder, project, "EDICAO_OK")
            log = next((folder / "data").rglob("porymap.log")).read_text()
            cells = [line.split("CELULA ")[1] for line in log.splitlines() if "CELULA " in line]
            result = []
            for line, (x, y, old, new) in zip(cells, changes, strict=True):
                u, v, value = map(int, line.split())
                if (x, y, new) != (u, v, value):
                    raise ValueError(line)
                result.append([u, v, old, value])
            edits[str(lid)] = result
            print("Porymap 6.3.1", name, len(result), flush=True)
    (out / "edicao.json.gz").write_bytes(
        gzip.compress(json.dumps(edits, separators=(",", ":")).encode(), mtime=0)
    )
    return edits
