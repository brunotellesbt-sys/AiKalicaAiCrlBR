"""Canal horizontal, enseada de Petalburg e dois poços de mergulho."""

from pathlib import Path
import json
import struct
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from testar import execute

SEA, REEF = 0x1170, 0x15F9
BRIDGE = {
    (95, 85): (105, 752, 6, 8),
    (93, 60): (111, 752, 8, 8),
    (95, 91): (119, 752, 9, 8),
    (94, 73): (150, 806, 8, 2),
}
ROOMS = [
    (93, 9),
    (94, 2),
    *BRIDGE,
    (93, 93),
    (94, 16),
    (94, 28),
    (94, 79),
    (95, 98),
    (94, 30),
    (93, 79),
    (94, 55),
]


def shape(key, w, h, raw):
    a = [list(row) for row in struct.iter_unpack(f"<{w}H", raw)]

    def line(y, left, right, block=REEF):
        for x in range(left, right + 1):
            assert a[y][x] in (SEA, REEF), (key, x, y)
            a[y][x] = block

    if key in BRIDGE and key != (94, 73):
        _, _, w, h = BRIDGE[key]
        a = [[REEF if y in (0, 7) else SEA] * w for y in range(h)]
        # Bancos alternados deixam quatro fileiras livres no centro.
        x, y = {(95, 85): (2, 6), (93, 60): (2, 1), (95, 91): (5, 6)}[key]
        line(y, x, x + 1)
    elif key == (93, 9):
        for y in range(29, 47):
            line(y, 35, 42, SEA)
        line(29, 35, 35)
        line(30, 34, 34)
    elif key == (94, 2):
        for y in range(1, 7):
            line(y, 24, 33, SEA)
        for y in (0, 7):
            line(y, 24, 33)
        line(1, 29, 30)
    elif key == (93, 93):
        for y in range(16):
            line(y, 0, 7, SEA)
        line(16, 0, 30)
        for y in range(17, 23):
            line(y, 0, 0, SEA)
        line(23, 0, 24)
        for y in range(24, h):
            line(y, 8, 15, SEA)
        for x, y in ((3, 17), (10, 22), (15, 17), (21, 22), (29, 17), (25, 26), (29, 29)):
            line(y, x, x + 1)
    elif key == (94, 16):
        for y in range(h):
            line(y, 0, 7, SEA)
        line(3, 17, 17)
    elif key == (94, 28):
        # O cais e a ilha ficam nas células originais. Abrir a enseada a leste.
        for y in range(h):
            for x in range(w):
                if a[y][x] in (SEA, REEF):
                    a[y][x] = SEA
        for y in range(8):
            line(y, 18, 18)
        line(7, 6, 18)
        line(8, 4, 5)
        line(8, 23, 23)
        for y in range(9, 19):
            line(y, 3, 3)
        line(19, 4, 5)
        line(20, 6, 6)
        line(21, 6, 6)
        line(22, 7, 8)
        line(23, 9, 16)
        for y in range(9, h):
            line(y, 23, 23)
        for y in range(24, h):
            line(y, 16, 16)
        for x, y in (
            (7, 8),
            (14, 8),
            (4, 12),
            (4, 16),
            (7, 20),
            (13, 22),
            (21, 11),
            (21, 18),
            (17, 25),
            (21, 28),
        ):
            line(y, x, x + 1)
    elif key == (94, 73):
        line(1, 1, 1)
    elif key == (94, 79):
        line(0, 1, 5, SEA)
    elif key == (95, 98):
        line(0, 9, 14)
        line(1, 5, 6)
        line(6, 11, 12)
        line(1, 16, 17)
    elif key == (94, 30):
        for x, y in ((4, 1), (10, 6), (17, 1), (22, 6), (28, 1), (29, 6)):
            line(y, x, x + 1)
    elif key in ((93, 79), (94, 55)):
        # Remover o tapete sólido de pedras. Preservar cada ponto de Dive.
        for y in range(h):
            for x in range(w):
                if a[y][x] == REEF:
                    a[y][x] = SEA
        line(7, 8, 14)
        line(8, 7, 7)
        line(8, 15, 15)
        for y in range(9, 13):
            line(y, 6, 6)
        for y in range(9, 18):
            line(y, 16, 16)
        line(18, 15, 15)
        line(19, 14, 14)
        line(10, 15, 15)
        line(8, 10, 11)
        if key == (93, 79):
            line(12, 0, 6)
            line(19, 0, 14)
            line(13, 3, 4)
            line(18, 7, 8)
        else:
            for y in range(13, 18):
                line(y, 6, 6)
            line(18, 7, 7)
            line(19, 7, 7)
            line(20, 7, 7)
            line(20, 14, 14)
            line(14, 7, 7)
    else:
        raise ValueError(key)
    return w, h, [v for row in a for v in row]


def edit(folder, name, width, height, values):
    """Consume the editor's own output, including a readback of every block."""
    cfg, script = folder / "porymap.user.cfg", folder / "costa.js"
    before = cfg.read_bytes()
    assert not script.exists()
    try:
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=costa.js:1\n"
        )
        script.write_text(f"""
export function onMapOpened(n) {{
    if (n !== "{name}") return;
    const cells = {json.dumps(values)}, w = {width}, h = {height};
    if (map.getWidth() !== w || map.getHeight() !== h) map.setDimensions(w, h);
    for (let i=0; i<cells.length; ++i) {{
        let x = i%w, y = Math.floor(i/w);
        if (map.getBlock(x,y).rawValue !== cells[i])
            map.setBlock(x, y, cells[i], false, false);
    }}
    map.commit();
    for (let y=0; y<h; ++y) {{
        let row = [];
        for (let x=0; x<w; ++x) row.push(map.getBlock(x,y).rawValue);
        utility.log("OESTE_ROW " + JSON.stringify(row));
    }}
    utility.log("OESTE_OK " + n);
}}
""")
        with TemporaryDirectory() as tmp:
            execute("porymap", Path(tmp), folder, "OESTE_OK " + name)
            rows = [
                json.loads(line.split("OESTE_ROW ")[1])
                for line in (Path(tmp) / "log").read_text().splitlines()
                if "OESTE_ROW " in line
            ]
            output = [v for row in rows for v in row]
            assert output == values and len(rows) == height
            return struct.pack(f"<{len(output)}H", *output)
    finally:
        script.unlink(missing_ok=True)
        cfg.write_bytes(before)


def prepare(folder, dest):
    dest.mkdir(parents=True, exist_ok=True)
    index = (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines()[1:]
    names = {(int(g), int(n)): name for g, n, name, _ in (v.split("\t") for v in index)}
    table = json.loads((folder / "data/layouts/layouts.json").read_bytes())
    layouts = {v["id"]: v for v in table["layouts"]}
    for k in ROOMS:
        name = names[k]
        info = json.loads((folder / "data/maps" / name / "map.json").read_bytes())
        cfg = layouts[info["layout"]]
        raw = (folder / cfg["blockdata_filepath"]).read_bytes()
        w, h, cells = shape(k, cfg["width"], cfg["height"], raw)
        data = edit(folder, name, w, h, cells)
        (dest / ("%d-%d.bin" % k)).write_bytes(data)
        print(name, w, h, flush=True)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
