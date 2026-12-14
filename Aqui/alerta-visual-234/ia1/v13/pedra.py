"""Reproduz a segunda pedra incompleta do caso 03, sem editar a ROM."""
import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from capturar import BASE, DOWN, FIELD, LEFT, RIGHT, Regional, digest


def run(ed, roms, bridge, output):
    rom = roms.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    out = output / ed
    out.mkdir(exist_ok=True, parents=True)
    core = ctypes.CDLL(str(bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    path = []
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / "origem.sav"
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as z:
            seed.write_bytes(z.read("A/lilycove.sav"))
        game = Regional(core, rom, seed, Path(tmp), FIELD)
        game.output, game.inputs, game.steps, game.meta = out, [], [], {}

        def check(x):
            assert game.location() == (0, 30) and game.unlocked() and game.surfing()
            assert game.position() == (x, 47), (x, game.position(), path)
            path.append(game.position())

        def step(key, x):
            # A primeira entrada pode apenas virar o avatar.
            for _ in range(2):
                game.press(key, 1, 30)
                if game.position() == (x, 47):
                    break
            check(x)

        try:
            game.fast_text()
            core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)  # Repel
            game.warp((0, 30), 5, 47)
            core.frames(140, 0)
            check(5)
            for x in (4, 3, 2, 1):
                step(LEFT, x)
                if x in (2, 1):
                    game.press(DOWN, 24, 42)
                    check(x)
            saved = game.save_continue(Path(tmp) / "pedra.sav")
            check(1)
            for x in (2, 3, 4, 5):
                step(RIGHT, x)
            frame = game.photo("rota115")
            frame["sha256"] = digest(out / frame["arquivo"])
            result = dict(rom=digest(rom), origem=digest(seed), percurso=path,
                          save=saved, comandos=game.inputs, quadro=frame)
            (out / "rota115.json").write_text(json.dumps(result, indent=2) + "\n")
            print(ed, path)
        finally:
            core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    for edition in ("Normal", "Hard"):
        run(edition, *(Path(arg) for arg in sys.argv[1:]))
