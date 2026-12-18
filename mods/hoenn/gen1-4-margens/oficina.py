"""Reaplica o lote pelo Porymap 6.3.1 em uma extração limpa do projeto de entrada."""
from collections import defaultdict
import json
from pathlib import Path
import re
from struct import pack_into
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from testar import execute

MAPS = {"96.7", "0.30", "0.3", "37.0", "37.3", "76.17", "93.9"}
SCRIPT = """
export function onMapOpened(name) {
    if (name !== %s) return;
    for (const [x,y,old,next] of %s) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Origem divergente");
        map.setBlock(x,y,next,false,false);
        utility.log("CELULA " + x + " " + y + " " + map.getBlock(x,y).rawValue);
    }
    utility.log("EDICAO_OK");
}
"""


def run(project):
    changes = defaultdict(list)
    for line in (HERE / "grade.tsv").read_text().splitlines()[1:]:
        key, x, y, old, new = line.split()
        if key in MAPS:
            changes[key].append((int(x), int(y), int(old,16), int(new,16)))
    names = {}
    for line in (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines()[1:]:
        g, n, name, _ = line.split("\t")
        names[f"{g}.{n}"] = name
    layouts = json.loads((project / "data/layouts/layouts.json").read_bytes())
    cfg = project / "porymap.user.cfg"
    original = cfg.read_bytes()
    js = project / "margens.js"
    if js.exists():
        raise ValueError("Use uma extração nova do ZIP")
    for key, rows in changes.items():
        name = names[key]
        path = project / "data/maps" / name / "map.json"
        info = json.loads(path.read_bytes())
        layout = next(r for r in layouts["layouts"] if r["id"] == info["layout"])
        grid = project / layout["blockdata_filepath"]
        data = bytearray(grid.read_bytes())
        w,h = layout["width"],layout["height"]
        # Coordenadas externas só se aplicam ao Continue dos mapas conectados.
        cells = [(x,y,a,b) for x,y,a,b in rows if 0<=x<w and 0<=y<h]
        try:
            cfg.write_text(f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=margens.js:1\n")
            js.write_text(SCRIPT % (json.dumps(name),json.dumps(cells)))
            with TemporaryDirectory() as folder:
                execute("porymap",Path(folder),project,"EDICAO_OK")
                log = (Path(folder) / "log").read_text()
        finally:
            cfg.write_bytes(original)
            js.unlink(missing_ok=True)
        result = [tuple(map(int,q)) for q in re.findall(r"CELULA (\d+) (\d+) (\d+)",log)]
        if result != [(x,y,b) for x,y,a,b in cells]:
            raise ValueError(name)
        for x,y,value in result:
            pack_into("<H",data,2*(x+y*w),value)
        grid.write_bytes(data)
        if key=="93.9":
            actor, = [a for a in info["object_events"] if a["journey_local_id"]==4]
            if (actor["x"],actor["y"],actor["elevation"]) != (27,17,3):
                raise ValueError("Conferir nadador")
            actor.update(x=28,y=18,elevation=1)
            path.write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n")
        print(key,name,len(result),flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
