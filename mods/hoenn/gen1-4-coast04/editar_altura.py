"""Aplicar a alteração de J9 e J1525 pela API do Porymap 6.3.1."""

import re
import sys
from pathlib import Path
from shutil import copyfile
from struct import pack_into
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/porymap"))
from testar import execute


def apply(project, name, lid, width, marker, count, *, source=HERE / "altura.js"):
    cfg = project / "porymap.user.cfg"
    original = cfg.read_bytes()
    script = project / "altura.js"
    grid = project / f"data/layouts/J{lid}/map.bin"
    if script.exists():
        raise FileExistsError(script)
    try:
        copyfile(source, script)
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=altura.js:1\n"
        )
        with TemporaryDirectory() as tmp:
            execute("porymap", Path(tmp), project, marker)
            log = (Path(tmp) / "log").read_text()
    finally:
        cfg.write_bytes(original)
        script.unlink(missing_ok=True)
    changes = [tuple(map(int, q)) for q in re.findall(r"CELULA (\d+) (\d+) (\d+)", log)]
    if len(changes) != count or len({(x, y) for x, y, _ in changes}) != count:
        raise ValueError((name, changes))
    data = bytearray(grid.read_bytes())
    for x, y, block in changes:
        if lid in (1525, 9):
            assert block == 0x1170
        else:
            i = 2 * (x + y * width)
            assert block & 0xFC00 == int.from_bytes(data[i : i + 2], "little") & 0xFC00
        pack_into("<H", data, 2 * (x + y * width), block)
    grid.write_bytes(data)
    print(name, len(changes), flush=True)


if __name__ == "__main__":
    project = Path(sys.argv[1]).resolve()
    apply(project, "EverGrandeCity", 9, 40, "EVER_OK 14", 14)
    apply(project, "JourneyAtlasCoast04", 1525, 8, "COAST04_OK 48", 48)
