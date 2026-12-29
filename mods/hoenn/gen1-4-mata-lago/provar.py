"""Testar só a faixa do lago e a troca das duas câmeras no mGBA."""

import ctypes
import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
coast = run_path(str(HERE.parent / "gen1-4-dewford-praia/provar.py"))
field = coast["field"]
EAST, WEST = (0, 36, 0, 19), (0, 35, 39, 99)


def run(lib, base, final, out, edition):
    folder = out / edition
    folder.mkdir(exist_ok=True, parents=True)
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def boot(rom, save):
        g = coast["RoofRun"](c, rom, save, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def check(expected):
        actual = (*g.location(), *g.position())
        assert actual == expected and g.unlocked(), (expected, actual)

    def frame(name, point):
        check(point)
        result[tag][name] = [*point, bool(g.surfing())]
        image = Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB")
        image.save(folder / f"{name}-{tag}.png")
        print(edition, name, tag, result[tag][name], flush=True)

    def walk(key, point, wait=155):
        start = (*g.location(), *g.position())
        for _ in range(2):  # O primeiro toque pode apenas virar o personagem.
            g.press(field["DIR"][key][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if (*g.location(), *g.position()) != start:
                break
        c.frames(wait, 0)
        check(point)

    def crossing(prefix):
        frame(prefix + "121", EAST)
        walk("L", WEST)
        frame(prefix + "120", WEST)
        walk("R", EAST)
        frame(prefix + "volta", EAST)
        walk("D", EAST)
        assert not g.surfing()

    result = {}
    for tag, source in (("antes", base), ("depois", final)):
        rom = source / f"Pokemon-Journey-Gen1-4-{edition}.gba"
        result[tag] = {"sha256": sha256(rom.read_bytes()).hexdigest()}
        g = boot(rom, seed)
        for x in (14, 19, 26, 33, 36):
            g.warp((0, 35), x, 99)
            c.frames(155, 0)
            frame(f"lago{x}", (0, 35, x, 99))
        g.warp(EAST[:2], *EAST[2:])
        c.frames(155, 0)
        crossing("")
        battery = folder / f"{tag}.sav"
        g.save_continue(battery)
        c.frames(100, 0)
        crossing("continue-")
        c.stop()
    g = boot(rom, folder / "antes.sav")
    c.frames(100, 0)
    crossing("legado-")
    walk("L", WEST)
    walk("D", WEST)
    assert not g.surfing()
    # Da quina oeste até a saída, tentar avançar ao sul em cada coluna.
    # Só o início do trecho de água usa posicionamento assistido.
    g.warp((0, 35), 12, 99)
    c.frames(155, 0)
    c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)  # repelente
    shore = result[tag]["margem"] = []
    for x in range(12, 39):
        point = (0, 35, x, 99)
        if x > 12:
            walk("R", point, 0)
        check(point)
        walk("D", point, 0)
        assert g.surfing()
        shore.append([*g.location(), *g.position()])
        if x in (12, 38):
            frame(f"limite{x}", point)
    c.stop()
    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / f"{edition}.zip", "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json") or f.name in ("antes.sav", "depois.sav"):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
