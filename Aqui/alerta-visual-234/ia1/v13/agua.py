"""Reproduz a entrada a pé no mar de 37.56 a partir do terreno seco."""
import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from capturar import BASE, DOWN, FIELD, LEFT, RIGHT, UP, Regional, digest


def walk(core, rom, seed, out, x, y, vertical, reproduce):
    game = Regional(core, rom, seed, seed.parent, FIELD)
    game.output, game.inputs, game.steps, game.meta = out, [], [], {}
    path = []
    dy = 1 if vertical == DOWN else -1
    prefix = f"agua-{x}-{y}-{y-dy}"

    def check(xx, yy):
        position = game.position()
        path.append([*position, game.surfing()])
        assert game.location() == (37, 56) and game.unlocked() and not game.surfing(), path
        assert position == (xx, yy), (xx, yy, path)

    def step(key, xx, yy):
        for _ in range(2):
            game.press(key, 1, 30)
            if game.position() == (xx, yy):
                break
        check(xx, yy)

    def photo(label):
        frame = game.photo(f"{prefix}-{label}")
        frame["sha256"] = digest(out / frame["arquivo"])
        return frame

    try:
        game.fast_text()
        core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)  # Repel
        game.warp((37, 56), x, y - dy)
        core.frames(140, 0)
        check(x, y - dy)
        # Entregar uma bateria em terra. Daqui até o retorno, só controles.
        partida = out / f"{prefix}.sav"
        start = game.save_continue(partida)
        assert digest(partida) == start
        check(x, y - dy)
        step(vertical, x, y)
        shore = photo("terra")
        if reproduce:
            step(RIGHT, x + 1, y)
            step(RIGHT, x + 2, y)
        else:
            game.press(RIGHT, 20, 40)
            check(x, y)
        before = photo("antes")
        saved = game.save_continue(seed.parent / "reaberto.sav")
        check(x + (2 if reproduce else 0), y)
        after = photo("depois")
        if reproduce:
            step(LEFT, x + 1, y)
            step(LEFT, x, y)
        step(UP if vertical == DOWN else DOWN, x, y - dy)
        print(rom.stem, prefix, path, flush=True)
        return dict(inicio=start, percurso=path, save=saved, comandos=game.inputs, quadros=[shore, before, after])
    finally:
        core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("roms", "library", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--reproduzir", action="store_true", help="Exigir o defeito da v13")
    a = parser.parse_args()
    core = ctypes.CDLL(str(a.library.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed in ("Normal", "Hard"):
        folder = a.out / ed
        folder.mkdir(exist_ok=True, parents=True)
        rom = a.roms.resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        report = dict(rom=digest(rom), reproduzir=a.reproduzir, cenas=[])
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as archive:
            data = archive.read("A/lilycove.sav")
        for x, y, direction in ((15, 8, DOWN), (15, 8, UP), (18, 19, UP)):
            with TemporaryDirectory() as temp:
                seed = Path(temp) / "origem.sav"
                seed.write_bytes(data)
                report["origem"] = digest(seed)
                case = walk(core, rom, seed, folder, x, y, direction, a.reproduzir)
                report["cenas"].append(case)
        (folder / "agua.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    main()
