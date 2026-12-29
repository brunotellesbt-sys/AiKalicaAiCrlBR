"""Comparar as mesmas câmeras no mGBA, sobre a base e a edição final."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
previous = run_path(str(HERE.parent / "gen1-4-dewford-praia/provar.py"))
field = previous["field"]
VIEWS = {
    "lilycove": (0, 5, 6, 1),
    "loja": (0, 5, 35, 3),
    "esconderijo": (0, 5, 70, 0),
    "ever-grande": (0, 8, 37, 1),
    "rota104": (0, 19, 2, 6),
    "mata104": (0, 19, 2, 23),
    "chegada104": (93, 93, 31, 0),
    "quina104": (93, 93, 24, 0),
    "rota118": (0, 33, 5, 0),
    "praia118": (0, 33, 20, 0),
    "sul118": (0, 33, 57, 19),
    "rota131": (0, 46, 33, 0),
    "rota132": (0, 47, 68, 2),
    "sky-pillar": (24, 78, 11, 1),
    "entrada-pilar": (24, 78, 15, 22),
    "southern": (26, 9, 27, 0),
    "knot": (37, 12, 22, 1),
    "kindle": (37, 45, 0, 120),
    "kin": (37, 14, 0, 21),
    "kin-leste": (37, 14, 21, 15),
    "kin-norte": (37, 14, 6, 3),
    "porto-kin": (37, 49, 43, 1),
    "sul-kanto": (76, 21, 55, 1),
    "enseada": (76, 27, 5, 0),
    "slateport": (0, 1, 0, 4),
    "rota110": (0, 25, 0, 5),
    "rota16": (37, 34, 1, 0),
    "rota15": (37, 33, 70, 16),
    "rota14": (37, 32, 2, 56),
    "rota14-mar": (90, 89, 0, 0),
    "bond": (37, 48, 73, 16),
    "bond-norte": (37, 48, 27, 0),
    "rota18": (37, 36, 53, 19),
    "costa": (90, 98, 36, 11),
    "faixa": (90, 98, 60, 11),
    "trainer-tower": (37, 58, 38, 39),
    "torre": (37, 58, 55, 0),
    "rustboro": (0, 3, 0, 6),
    "rota103": (0, 18, 27, 0),
    "rota121": (0, 36, 60, 19),
    "rota123": (0, 38, 96, 0),
    "cerulean": (37, 3, 36, 0),
    "rota6": (37, 24, 0, 39),
    "rota24": (37, 43, 23, 28),
    "canyon": (37, 60, 0, 73),
    "porto": (37, 44, 66, 14),
    "dewford": (0, 21, 47, 18),
    "casa": (0, 21, 64, 19),
}

def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def state():
        return (*g.location(), *g.position())

    def shot(name, key, x, y):
        print(ed, tag, name, state(), flush=True)
        assert state() == (*key, x, y) and g.unlocked()
        result[tag]["campo"][name] = (*state(), bool(g.surfing()))
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / f"{name}-{tag}.png")

    def step(direction):
        start = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if state() != start:
                break

    def boot(path, battery):
        obj = previous["RoofRun"](c, path, battery, folder, field["FIELD"])
        obj.output, obj.inputs, obj.steps, obj.meta = folder, [], [], {}
        obj.fast_text()
        return obj

    result = {}
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    for tag, rom in (("antes", base / name), ("depois", updated / name)):
        result[tag] = dict(sha256=sha256(rom.read_bytes()).hexdigest(), campo={})
        g = boot(rom, seed)
        # Evitar que a apresentação obrigatória do PokéNav cubra Rustboro.
        for var, value in ((0x405A, 7), (0x40D2, 2)):
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * (var - 0x4000), value)
        for scene, (group, num, x, y) in VIEWS.items():
            g.warp((group, num), x, y)
            c.frames(106, 0)
            shot(scene, (group, num), x, y)
        step("D")
        c.frames(155, 0)
        shot("cidade", (0, 11), 4, 0)
        result[tag]["save"] = g.save_continue(folder / f"{tag}.sav")
        c.frames(80, 0)
        shot("continue", (0, 11), 4, 0)
        step("U")
        c.frames(155, 0)
        shot("volta", (0, 21), 64, 19)
        c.stop()

    assert result["antes"]["campo"] == result["depois"]["campo"]
    g = boot(updated / name, folder / "antes.sav")
    c.frames(80, 0)
    shot("save-anterior", (0, 11), 4, 0)
    c.stop()
    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json") or f.name in ("antes.sav", "depois.sav"):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
