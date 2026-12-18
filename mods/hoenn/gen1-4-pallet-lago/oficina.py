"""Reaplica a edição do porto sobre uma extração do Porymap do #288."""
import json
from pathlib import Path
import re
from struct import pack_into
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
GRID = "data/layouts/J481/map.bin"
WIDTH = 26
# Gramado ao redor da casa e primeira linha das copas da Rota 21.
CELLS = [(25, y, 0x405, 0x3001) for y in (24, 26)]
CELLS += [(x, y, a + x%2, 0x3001) for y, a in [(27, 0x340e), (28, 0x341e)] for x in (24, 25)]
CELLS += [(x, 29, a, 0x040e + x%2) for x, a in enumerate(
    [0x416, 0x415, 0x414, 0x415, 0x414, 0x415, 0x3426, 0x3427], 18)]
# Retira a faixa isolada por trás do prédio e na lateral direita.
CELLS += [(x, 17, 0x3702 if x < 22 else 0x3703, 0x3001) for x in range(15, 23)]
CELLS += [(22, y, 0x1304 if y == 18 else 0x112c, 0x3001) for y in range(18, 25)]
# A borda usa a própria peça vertical do canal. Duas tábuas fecham a quina.
CELLS += [(11, 24, 0x112b, 0x32d9), (12, 24, 0x112b, 0x32da), (10, 25, 0x112b, 0x112c)]
# Tabuado sólido na porta. A margem ao lado está no nível do gramado.
CELLS += [(x, 25, {18: 0xf305, 22: 0x1301}.get(x, 0x1300),
           0x32da if x == 18 else 0x3001) for x in range(11, 23)]

JS = """
export function onMapOpened(name) {
    if (name !== "PalletTown_Frlg") return;
    for (const [x,y,old,next] of %s) {
        if (map.getBlock(x,y).rawValue !== old) throw new Error("Grade inesperada");
        map.setBlock(x,y,next,false,false);
        utility.log("BLOCO " + x + " " + y + " " + map.getBlock(x,y).rawValue);
    }
    utility.log("PALLET_OK");
}
"""


def run(folder):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    from testar import execute
    cfg = folder / "porymap.user.cfg"
    js = folder / "pallet.js"
    backups = {p: p.read_bytes() for p in (cfg, folder / "porymap.project.cfg")}
    if js.exists():
        raise ValueError("Extraia o ZIP em uma pasta nova")
    saved = bytearray((folder / GRID).read_bytes())
    with TemporaryDirectory() as tmp:
        try:
            cfg.write_text("recent_map_or_layout=PalletTown_Frlg\nuse_encounter_json=1\ncustom_scripts=pallet.js:1\n")
            js.write_text(JS % json.dumps(CELLS))
            execute("porymap", Path(tmp), folder, "PALLET_OK")
            log = (Path(tmp)/"log").read_text()
        finally:
            for p, data in backups.items():
                p.write_bytes(data)
            js.unlink(missing_ok=True)
    cells = [tuple(map(int, row)) for row in re.findall(r"BLOCO (\d+) (\d+) (\d+)", log)]
    if cells != [(x, y, b) for x, y, a, b in CELLS]:
        raise ValueError(cells)
    for x, y, b in cells:
        pack_into("<H", saved, 2*(y*WIDTH+x), b)
    (folder / GRID).write_bytes(saved)
    print("Porymap 6.3.1", len(cells), "blocos confirmados")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
