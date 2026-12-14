"""Reabre os 24 saves do #246 e cria os dois erros nos quatro perfis da IA 6."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import ctypes
import json
import sys

from percursos import (
    ALERT,
    FIELD,
    ISLAND,
    UP,
    LEFT,
    RIGHT,
    DOWN,
    Regional,
    check,
    cold,
    digest,
    move,
    photo,
    start,
)


def load(core, rom, out, seed):
    game = Regional(core, rom, seed, seed.parent, FIELD)
    game.output = out
    game.inputs, game.steps = [], []
    game.meta = dict(
        save=digest(seed),
        passos=[],
        saves=[],
        imagens=[],
        comandos=game.inputs,
        preparacoes=[],
    )
    game.fast_text()
    return game


def check_return(g, tag, x, y, grass):
    begin = g.progress()
    if grass:
        check(g, ISLAND, x, y + 1, False)
    else:
        check(g, ISLAND, x + 2, y, True)
    photo(g, tag + "-entrada")
    if not grass:
        move(g, LEFT, x + 1, y)
        move(g, LEFT, x, y, surf=False)
        move(g, DOWN, x, y + 1)
    move(g, UP, x, y)
    g.press(RIGHT, 20, 40)
    check(g, ISLAND, x, y, False)
    cold(g, tag)
    move(g, DOWN, x, y + 1)
    assert g.progress() == begin
    g.meta["protagonista"] = begin["protagonista"]
    return g.meta


def run(core, base, rom, out, ed):
    out.mkdir(exist_ok=True, parents=True)
    results = dict(base=digest(base), rom=digest(rom), legado={}, perfis={})
    with (
        TemporaryDirectory() as tmp,
        ZipFile(ALERT / "ia1/v13/legado-agua.zip") as archive,
    ):
        seed = Path(tmp) / "origem.sav"
        for x, y in ((15, 8), (18, 19)):
            for mode in ("surf", "pe"):
                for version in ("v12", "v13", "terra"):
                    tag = f"{version}-{x + 2}-{y}-{mode}"
                    print(ed, tag, flush=True)
                    seed.write_bytes(archive.read(f"{ed}/{tag}.sav"))
                    g = load(core, rom, out, seed)
                    try:
                        results["legado"][tag] = check_return(
                            g, tag, x, y, version == "terra"
                        )
                    finally:
                        core.stop()
        with ZipFile(
            ALERT.parent / f"ia6-kanto/chamada-portos/visitas-{ed}.zip"
        ) as archive:
            for name in sorted(archive.namelist()):
                if not (name.startswith("perfis/02-") and name.endswith(".sav")):
                    continue
                for grass in (False, True):
                    seed.write_bytes(archive.read(name))
                    g = load(core, base, out, seed)
                    persona = g.var(0x405F)
                    tag = f"heroi-{persona}-" + ("terra" if grass else "mar")
                    print(ed, tag, flush=True)
                    try:
                        if grass:
                            start(g, ISLAND, 17, 8, True)
                            move(g, LEFT, 16, 8)
                            move(g, LEFT, 15, 8)
                            move(g, DOWN, 15, 9)
                        else:
                            start(g, ISLAND, 15, 9, False)
                            move(g, UP, 15, 8)
                            move(g, RIGHT, 16, 8)
                            move(g, RIGHT, 17, 8)
                        cold(g, tag + "-anterior")
                        before = g.meta
                        initial = g.progress()
                    finally:
                        core.stop()
                    seed.write_bytes((out / (tag + "-anterior.sav")).read_bytes())
                    g = load(core, rom, out, seed)
                    try:
                        assert g.progress() == initial
                        results["perfis"][tag] = dict(
                            antes=before, depois=check_return(g, tag, 15, 8, grass)
                        )
                    finally:
                        core.stop()
    assert len(results["legado"]) == 12 and len(results["perfis"]) == 8
    (out / "legado.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    lib, base, roms, out, ed = sys.argv[1:]
    core = ctypes.CDLL(lib)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    run(
        core,
        (Path(base) / name).resolve(),
        (Path(roms) / name).resolve(),
        Path(out) / ed,
        ed,
    )
