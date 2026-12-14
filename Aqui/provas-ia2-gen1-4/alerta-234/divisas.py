"""Percorre as três ligações de Water Path e retoma os seis saves da IA 1."""

import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from percursos import (
    ALERT,
    BASE,
    ISLAND,
    LEFT,
    RIGHT,
    UP,
    DOWN,
    FIELD,
    Regional,
    check,
    cold,
    digest,
    move,
    photo,
    start,
)


def run(core, rom, ed, out):
    out.mkdir(exist_ok=True, parents=True)
    results = {}
    with (
        TemporaryDirectory() as folder,
        ZipFile(ALERT / "ia1/v13/water-path.zip") as archive,
    ):
        tmp = Path(folder)

        def boot(data, name):
            seed = tmp / "fonte.sav"
            seed.write_bytes(data)
            g = Regional(core, rom, seed, tmp, FIELD)
            g.output = out
            g.inputs, g.steps = [], []
            g.meta = dict(
                rom=digest(rom),
                save=digest(seed),
                preparacoes=[],
                passos=[],
                saves=[],
                imagens=[],
                comandos=g.inputs,
            )
            results[name] = g.meta
            g.fast_text()
            return g

        for x, y, origin in [(15, 8, 7), (15, 8, 9), (18, 19, 20)]:
            label = f"agua-{x}-{y}-{origin}"
            g = boot(archive.read(f"{ed}/{label}.sav"), label)
            try:
                check(g, ISLAND, x, origin, False)
                move(g, UP if origin > y else DOWN, x, y)
                g.press(RIGHT, 20, 40)
                check(g, ISLAND, x, y, False)
                photo(g, label + "-limite")
                move(g, DOWN if origin > y else UP, x, origin)
                cold(g, label + "-volta")
            finally:
                core.stop()
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as z:
            data = z.read("A/lilycove.sav")
        for number, last, y, offset in [
            (55, 71, 12, 0),
            (18, 23, 53, 40),
            (57, 47, 90, 80),
        ]:
            label = f"divisa-{number}"
            print(ed, label, flush=True)
            g = boot(data, label)
            try:
                start(g, ISLAND, 1, y, False)
                move(g, LEFT, 0, y)
                photo(g, label + "-antes")
                move(g, LEFT, last, y - offset, (37, number))
                photo(g, label + "-entrada")
                cold(g, label)
                move(g, RIGHT, 0, y, ISLAND)
                move(g, RIGHT, 1, y)
                photo(g, label + "-volta")
            finally:
                core.stop()
    (out / "divisas.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    lib, folder, output = sys.argv[1:]
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed in ("Normal", "Hard"):
        run(
            core,
            (Path(folder) / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve(),
            ed,
            Path(output) / ed,
        )
