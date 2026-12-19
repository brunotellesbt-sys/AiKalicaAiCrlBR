"""Reaplica cada bloco do porto sobre a base do #292 no Porymap 6.3.1."""
import json
from pathlib import Path
import re
from struct import iter_unpack, pack_into
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
JS = """
export function onMapOpened(name) {
    if (name !== %s) return;
    for (const [x,y,old,next] of %s) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Grade inesperada");
        map.setBlock(x,y,next,false,false);
        utility.log("BLOCO " + x + " " + y + " " + map.getBlock(x,y).rawValue);
    }
    utility.log("PORTOS_OK");
}
"""


def run(old, new):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from testar import execute
    names = {n: name for name, n in json.loads((old / "journey/origem.json").read_bytes())["mapas"].values()}
    cfg = old / "porymap.user.cfg"
    js = old / "portos.js"
    if js.exists():
        raise ValueError("Use uma extração nova")
    backups = {p: p.read_bytes() for p in (cfg, old / "porymap.project.cfg")}
    for p in (new / "data/tilesets").rglob("*"):
        dest = old / p.relative_to(new)
        if p.is_file() and p.read_bytes() != dest.read_bytes():
            dest.write_bytes(p.read_bytes())
    report = ["mapa\tx\ty\tantes\tdepois"]
    for layout in json.loads((old / "data/layouts/layouts.json").read_bytes())["layouts"]:
        path = layout["blockdata_filepath"]
        data = bytearray((old / path).read_bytes())
        target = (new / path).read_bytes()
        if data == target:
            continue
        name = names[int(layout["id"].split("_J")[1])]
        w = layout["width"]
        pairs = zip(iter_unpack("<H", data), iter_unpack("<H", target), strict=True)
        edits = [(i%w, i//w, a, b) for i, ((a,), (b,)) in enumerate(pairs) if a != b]
        with TemporaryDirectory() as tmp:
            try:
                cfg.write_text(f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=portos.js:1\n")
                js.write_text(JS % (json.dumps(name), json.dumps(edits)))
                execute("porymap", Path(tmp), old.resolve(), "PORTOS_OK")
                log = (Path(tmp) / "log").read_text()
            finally:
                for p, saved in backups.items():
                    p.write_bytes(saved)
                js.unlink(missing_ok=True)
        cells = [tuple(map(int, row)) for row in re.findall(r"BLOCO (\d+) (\d+) (\d+)", log)]
        if cells != [(x, y, b) for x, y, a, b in edits]:
            raise ValueError((name, cells))
        for x, y, b in cells:
            pack_into("<H", data, 2*(w*y+x), b)
        if data != target:
            raise ValueError(name)
        (old / path).write_bytes(data)
        report.extend(f"{name}\t{x}\t{y}\t{a:04x}\t{b:04x}" for x, y, a, b in edits)
        print("Porymap 6.3.1", name, len(edits), "blocos confirmados")
    if report != (HERE / "grade.tsv").read_text().splitlines():
        raise ValueError("Grade diferente do registro revisado")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
