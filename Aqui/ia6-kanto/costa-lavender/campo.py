"""Travessias pelo controle, com um warp de preparação por trecho."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
engine = run_path(str(HERE.parent / "margens/campo.py"))
Regional, FIELD, step = (engine[k] for k in ("Regional", "FIELD", "step"))

# Mapa de origem e destino em coordenadas locais, partindo do último tile.
EDGES = [
    ("praia", (96, 6, 10, 55), "D", (90, 0, 3, 0)),
    ("canal", (90, 0, 6, 5), "D", (90, 2, 5, 0)),
    ("norte", (90, 2, 5, 7), "D", (76, 17, 4, 0)),
    ("sul", (76, 17, 29, 59), "D", (90, 24, 3, 0)),
    ("enseada", (90, 24, 3, 7), "D", (90, 20, 5, 0)),
    ("saida22", (37, 30, 23, 26), "R", (90, 5, 0, 2)),
    ("cais22", (90, 5, 7, 2), "R", (90, 1, 0, 17)),
    ("saida23", (37, 30, 23, 59), "R", (90, 53, 0, 4)),
    ("mar23", (90, 53, 7, 2), "R", (90, 51, 0, 2)),
    ("curva23", (90, 53, 2, 0), "U", (90, 40, 11, 9)),
    ("estaleiro", (37, 30, 23, 60), "R", (76, 17, 0, 0)),
]


def run(lib, folder, edition, previous, current):
    folder.mkdir(parents=True, exist_ok=True)
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    result = {"edicao": edition, "rom": sha256((current / name).read_bytes()).hexdigest(),
              "travessias": [], "limites": [], "cais": []}

    def boot(base, save):
        g = Regional(c, (base / name).resolve(), save.resolve(), folder, FIELD)
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        c.frames(120, 0)
        for _ in range(15):
            if g.unlocked():
                break
            g.press(2, 2, 50)
        assert g.unlocked()
        return g

    def verify(target, surf=True):
        # A chamada do PokéNav interrompe o controle na volta ao estaleiro.
        for _ in range(20):
            if g.unlocked():
                break
            g.press(1, 2, 60)
        pos = (*g.location(), *g.position())
        assert pos == target and g.surfing() == surf and g.unlocked(), (pos, target, g.surfing())

    def start(where, surf=True):
        g.warp(where[:2], *where[2:])
        c.frames(140, 0)
        verify(where, surf)

    def cross(key, target):
        old = g.location()
        for _ in range(2):
            g.press(engine["DIR"][key][0], 7, 85)
            if g.location() != old:
                break
        verify(target)
        return target

    def reef(label, row, expected):
        # Recorte no mar, fora do jogador. A textura das ondas tem até sete
        # pixels claros nesse miolo de 10x10. A pedra tem mais de vinte.
        with Image.open(folder / (label + ".png")) as im:
            for i, stone in enumerate(expected):
                x, y = 136 + 16*i, 80 + 16*row
                patch = im.convert("RGB").crop((x-5, y-5, x+5, y+5))
                pixels = patch.get_flattened_data() if hasattr(patch, "get_flattened_data") else patch.getdata()
                count = sum(r > 148 and g > 148 for r, g, _ in pixels)
                assert (count > 15) == stone, (label, i, count, stone)

    origin = (76, 17, 61, 19)
    battery = folder / "anterior.sav"
    g = boot(previous, seed)
    start(origin)
    g.photo("antes")
    result["save_base"] = g.save_continue(battery)
    c.stop()
    g = boot(current, battery)
    verify(origin)
    g.photo("depois")
    step(g, "R", True)
    step(g, "D")
    step(g, "U")
    result["save_novo"] = g.save_continue(folder / "novo.sav")
    verify(origin)
    g.photo("retomada")
    reef("antes", 0, [True]*5)
    for view in ("depois", "retomada"):
        reef(view, 0, [True] + [False]*4)
    for label, src, key, dst in EDGES:
        start(src)
        g.photo(label)
        to = cross(key, dst)
        g.photo(label + "-ida")
        if label == "saida23":
            step(g, "D", True)
            verify(dst)
        back = cross(engine["BACK"][key], src)
        g.photo(label + "-volta")
        result["travessias"].append([label, src, key, to, back])
        print(edition, label, to, back, flush=True)
    reef("estaleiro", 0, [False]*5)
    reef("saida23-ida", 1, [True]*5)
    for label, pos, key in [
        ("parede", (37, 30, 23, 43), "R"),
        ("direita", (90, 2, 5, 4), "R"),
        ("esquerda", (90, 2, 0, 4), "L"),
        ("quina", (76, 17, 63, 36), "U"),
        ("leste", (76, 17, 63, 50), "R"),
        ("topo", (76, 17, 35, 0), "U"),
        ("fundo", (76, 17, 25, 59), "D"),
    ]:
        start(pos)
        step(g, key, True)
        verify(pos)
        g.photo(label)
        result["limites"].append([label, pos, key])
    for x, y, key in [(5, 13, "D"), (31, 39, "L"), (8, 27, "D")]:
        start((76, 17, x, y))
        g.photo(f"surf-{x}")
        land = step(g, key)
        verify((76, 17, *land), False)
        g.photo(f"madeira-{x}")
        result["cais"].append([[x, y], land])
    c.stop()
    (folder / "prova.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    lib, folder, edition, previous, current = sys.argv[1:]
    run(Path(lib), Path(folder), edition, Path(previous), Path(current))
