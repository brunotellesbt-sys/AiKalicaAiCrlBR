"""Caminha nas sete bordas leste do #233, salva e repete após Continue."""
import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from capturar import BASE, FIELD, LEFT, RIGHT, Regional, digest

# Em 37.30 (18,36) e 37.56 (17,19) há itens. Inicie na linha seguinte.
POINTS = ((8, 22, 6), (30, 19, 37), (30, 19, 57), (30, 19, 86),
          (56, 15, 9), (56, 18, 20), (61, 66, 2))


def walk(core, rom, seed, out, n, x, y):
    game = Regional(core, rom, seed, seed.parent, FIELD)
    game.output, game.inputs, game.steps, game.meta = out, [], [], {}
    path = []

    def check(target):
        assert game.location() == (37, n) and game.unlocked() and not game.surfing()
        assert game.position() == (target, y), (n, target, y, game.position(), path)
        path.append(game.position())

    def step(key, target):
        for _ in range(2):
            game.press(key, 1, 30)
            if game.position() == (target, y):
                break
        check(target)

    try:
        game.fast_text()
        assert game.progress()["insignias"] == [255, 255, 255]
        game.warp((37, n), x - 1, y)
        core.frames(140, 0)
        check(x - 1)
        step(RIGHT, x)
        game.press(RIGHT, 20, 38)
        check(x)
        frame = game.photo(f"37-{n}-{x}-{y}")
        frame["sha256"] = digest(out / frame["arquivo"])
        saved = game.save_continue(seed.parent / "margem.sav")
        check(x)
        step(LEFT, x - 1)
        step(RIGHT, x)
        step(LEFT, x - 1)
        print(rom.stem, n, path, flush=True)
        return dict(quadro=frame, percurso=path, save=saved, comandos=game.inputs)
    finally:
        core.stop()


def audit(roms, library, out):
    core = ctypes.CDLL(str(library.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed in ("Normal", "Hard"):
        folder = out / ed
        folder.mkdir(exist_ok=True, parents=True)
        rom = roms.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        report = dict(rom=digest(rom), cenas=[])
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as archive:
            data = archive.read("A/lilycove.sav")
        for point in POINTS:
            with TemporaryDirectory() as temp:
                seed = Path(temp) / "origem.sav"
                seed.write_bytes(data)
                report["origem"] = digest(seed)
                report["cenas"].append(walk(core, rom, seed, folder, *point))
        (folder / "margens.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    audit(*map(Path, sys.argv[1:]))
