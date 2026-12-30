"""Cruzar a faixa de Lavender com o direcional e uma bateria da versão anterior."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "apoio-surf-b"))
from campo import Atlas, Field

BEACH, SEA, COAST = "JourneyLavenderBeach", "Sea000", "Coast07"
PATH = [(BEACH, 8, 55), *((SEA, 1, y) for y in range(6)), (COAST, 0, 0)]


def overlaps(lib, rom, atlas, battery, folder):
    """Provar por onde o jogador passa nas duas câmeras ainda em aberto."""
    folder.mkdir(exist_ok=True)
    for sea, coast, x, y in [("Sea040", "Coast23", 9, 9), ("Sea495", "Coast01", 1, 25)]:
        path = [("inicio", sea, x, y), ("O", sea, x - 1, y)]
        if sea == "Sea495":
            path.extend([("O", "Sea509", 16, 1), ("L", sea, 0, 25)])
        path.extend([("L", sea, x, y), ("S", coast, 0, 0), ("N", sea, x, y)])
        log = {"sha256": sha256(atlas.g.data).hexdigest(), "steps": []}
        with TemporaryDirectory() as tmp:
            field = Field(lib, rom, battery, Path(tmp), folder, atlas)
            c = field.c
            try:
                for i, (act, name, u, v) in enumerate(path):
                    step = field.check(act, name, u, v, True, f"{sea}-{i}")
                    assert c.read16(0x02035B3C) == 0
                    assert c.read32(0x02001AA0) == 0x08000000 + atlas.g.layouts[atlas.g.lids[atlas.ids[name]]]
                    # Bloco a oeste da entrada no mar e sua projeção no porto.
                    width, grid = c.read32(0x03002610), c.read32(0x03002618)
                    a, b = (-1, -1) if name == coast else (x - 1, y)
                    tile = None if name == "Sea509" else c.read16(grid + 2 * ((b + 7) * width + a + 7))
                    log["steps"].append([*step, tile])
            finally:
                c.stop()
        (folder / f"{sea}.json").write_text(json.dumps(log, indent=2) + "\n")


def run(lib, base, current, out, ed):
    out.mkdir(parents=True, exist_ok=True)
    seed = battery = HERE.parent / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    for root, batch in [(base, "antes"), (current, "depois")]:
        rom = root / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        atlas = Atlas(rom)
        if batch == "depois":
            overlaps(lib, rom, atlas, seed, out / "sobreposicoes")
        folder = out / batch
        folder.mkdir(exist_ok=True)
        log = {"sha256": sha256(atlas.g.data).hexdigest(), "steps": [], "saves": {}}
        with TemporaryDirectory() as tmp:
            field = Field(lib, rom, battery, Path(tmp), folder, atlas)
            c = field.c

            def record(i, act, name):
                n, x, y = PATH[i]
                key = atlas.ids[n]
                assert field.state() == (*key, x, y, True) and field.g.unlocked()
                assert c.read16(0x02035B3C) == 0
                lid = atlas.g.lids[key]
                assert c.read32(0x02001AA0) == atlas.g.layouts[lid] + 0x08000000
                log["steps"].append([act, *field.state(), lid, name])
                for phase in range(3 if i in (0, 1, 6, 7) else 1):
                    if phase:
                        c.frames(12, 0)
                    raw = ctypes.string_at(c.image(), 240 * 160 * 4)
                    im = Image.frombytes("RGBA", (240, 160), raw)
                    im.convert("RGB").save(folder / f"{name}-{phase}.png")

            def save(i, name):
                c.frames(120, 0)
                log["saves"][name] = field.g.save_continue(folder / f"{name}.sav")
                record(i, "Continue", name)

            try:
                if batch == "antes":
                    field.check("inicio", *PATH[0], True, None)
                    c.frames(100, 0)
                    save(0, "praia")
                    battery = folder / "praia.sav"
                else:
                    record(0, "Continue", "praia")
                for i in range(1, 8):
                    field.check("S", *PATH[i], True, None)
                    record(i, "S", f"ida{i}")
                if batch == "depois":
                    save(7, "cais")
                for i in reversed(range(7)):
                    field.check("N", *PATH[i], True, None)
                    record(i, "N", f"volta{i}")
                    if i == 6 and batch == "depois":
                        save(i, "canal")
                        field.check("O", *PATH[i], True, None)
                        record(i, "O", "recife")
            finally:
                c.stop()
            (folder / "log.json").write_text(json.dumps(log, indent=2) + "\n")
            print(batch, ed, len(log["steps"]), flush=True)

    with ZipFile(out.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(out.glob("*/*")):
            z.write(f, f.relative_to(out))


if __name__ == "__main__":
    lib, base, current, folder = map(Path, sys.argv[1:5])
    ed = sys.argv[5]
    run(lib, base, current, folder / ed, ed)
