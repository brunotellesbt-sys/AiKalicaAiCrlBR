"""Conferir a grade que o mGBA carrega para cada mapa editado."""

import json, sys, ctypes
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from runpy import run_path
from struct import unpack

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/porymap"))
from campanha import Campaign, terrain, EVENTS

proof = run_path(str(HERE / "provar.py"))
entries = run_path(str(HERE / "oficina.py"))["entries"]
ROOT = proof["ROOT"]


def scan(lib, rom, folder, ed):
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder.mkdir(parents=True, exist_ok=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    game = Campaign(rom.read_bytes())

    def boot():
        g = proof["SeaRun"](c, rom, seed, folder, proof["field"]["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    g = boot()
    verified = {}
    pending = entries()
    # Conferir também o estaleiro do PR 298 na versão integrada.
    pending[76, 17] = [(63, y, 0x1643, 0x152B) for y in range(35)]
    for key, rows in pending.items():
        w, h, b, *_ = terrain(game.data, game.layouts[game.lids[key]])
        data = unpack(f"<{w*h}H", b)
        m = game.map(key)
        events = {(e["x"], e["y"]) for kind in EVENTS for e in m[kind]}

        def point(i):
            return i % w, i // w

        points = [
            point(i)
            for i, v in enumerate(data)
            if v in (0x1170, 0x112B, 0x1273) and point(i) not in events
        ]
        if not points:
            points = [point(i) for i, v in enumerate(data) if v & 0xC00 == 0 and point(i) not in events]
        # Salas de cenário 2x2 sem piso livre permitem somente a leitura da grade.
        if not points:
            points = [rows[0][:2]]
        x0, y0, _, _ = rows[0]
        xy = min(points, key=lambda p: abs(p[0] - x0) + abs(p[1] - y0))
        # Ignorar as cenas de chegada em Four e da Devon no save de teste.
        if key == (37, 15):
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x186, 1)
        if key == (0, 3):
            for var, value in [(0x5A, 7), (0x21, 900)]:
                c.write16(c.read32(0x030052CC) + 0x2198 + 2 * var, value)
        try:
            g.warp(key, *xy)
            width = c.read32(0x03002610)
            grid = c.read32(0x03002618)
            assert width == w + 15, (width, w)
            for x, y, _, new in rows:
                actual = c.read16(grid + 2 * ((y + 7) * width + x + 7)) & 0xFFFF
                assert actual == new, (x, y, hex(actual), hex(new))
            verified["%d.%d" % key] = [*xy, len(rows)]
        except AssertionError as err:
            print("Falha", key, xy, g.location(), g.position(), err, flush=True)
            c.stop()
            g = boot()
        if len(verified) % 50 == 0:
            print(ed, len(verified), flush=True)
    c.stop()
    print(ed, len(verified), sum(r[2] for r in verified.values()))
    (folder / (ed + ".json")).write_text(
        json.dumps(dict(rom=sha256(game.data).hexdigest(), mapas=verified), separators=(",", ":")) + "\n"
    )
    assert len(verified) == len(pending)


if __name__ == "__main__":
    ed = sys.argv[4]
    scan(
        Path(sys.argv[1]).resolve(),
        Path(sys.argv[2]).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba",
        Path(sys.argv[3]).resolve(),
        ed,
    )
