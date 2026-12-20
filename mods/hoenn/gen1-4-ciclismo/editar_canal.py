"""Executa a edição das três grades na API do Porymap e lê o resultado."""

import json
from struct import pack_into, unpack_from
import canal
from testar import execute


def edit(root, project):
    cfg = project / "porymap.user.cfg"
    initial = cfg.read_bytes()
    script = project / "editar.js"
    paths = set()
    for lid, name, w, h, draw in [
        (509, "Route18_Frlg", 60, 20, canal.coast),
        (1836, "JourneyCeladonChannel", 52, 70, canal.channel),
        (1837, "JourneyCyclingChannel", canal.W, canal.H, canal.passage),
    ]:
        work = root / name
        work.mkdir()
        path = f"data/layouts/J{lid}/map.bin"
        paths.add(path)
        raw = bytearray((project / path).read_bytes())
        grid = [list(unpack_from(f"<{w}H", raw, y * 2 * w)) for y in range(h)]
        draw(grid)
        cells = [
            (x, y, old, v)
            for y, row in enumerate(grid)
            for x, v in enumerate(row)
            if (old := unpack_from("<H", raw, 2 * (w * y + x))[0]) != v
        ]
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=editar.js:1\n"
        )
        script.write_text(
            "const edits="
            + json.dumps(cells)
            + ";\nconst target="
            + json.dumps(name)
            + """;
export function onMapOpened(name) {
    if (name !== target) return;
    for (const [x,y,old,v] of edits) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Base incorreta");
        map.setBlock(x,y,v,false,false);
        utility.log("BLOCO "+x+" "+y+" "+map.getBlock(x,y).rawValue);
    }
    utility.log("ROTA_OK");
}
"""
        )
        execute("porymap", work, project, "ROTA_OK")
        log = next((work / "data").rglob("porymap.log")).read_text()
        saved = [
            line.split("BLOCO ")[1] for line in log.splitlines() if "BLOCO " in line
        ]
        for line, (x, y, _, v) in zip(saved, cells, strict=True):
            i, j, value = map(int, line.split())
            if (i, j, value) != (x, y, v):
                raise ValueError(line)
            pack_into("<H", raw, 2 * (j * w + i), value)
        (project / path).write_bytes(raw)
        print("Porymap 6.3.1", name, len(cells), flush=True)
    cfg.write_bytes(initial)
    script.unlink()
    return paths
