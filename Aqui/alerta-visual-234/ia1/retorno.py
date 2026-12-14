"""Reabre partidas da base e provoca as duas abordagens da Rota 10."""
import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from atores import (FIELD, ROOT, PACK, Regional, START, END, UP, RIGHT, sha, place,
                    check_frame, flag, picture, inventory, walk)


def approach(game, local, frames, out):
    core = game.c
    trainer = {3: 926, 5: 925}[local]
    x, y = {3: (11, 72), 5: (10, 45)}[local]
    flag(game, 0x500 + trainer, False)
    place(game, (37, 28), x, y)
    core.frames(90, 0)
    before = check_frame(game, local, frames)
    picture(core).save(out / f"{local}-inicio.png")
    trace = [before["xy"]]
    if local == 5:
        game.press(UP, 11, 16)
    else:
        # Reach the same row from the west, then enter the trainer's line of sight.
        game.press(UP, 11, 29)
        game.press(UP, 11, 29)
        for _ in range(6):
            if not game.unlocked():
                break
            game.press(RIGHT, 11, 21)
    for _ in range(95):
        core.frames(4, 0)
        pos = game.actors()[str(local)]
        if pos != trace[-1]:
            trace.append(pos)
            picture(core).save(out / f"{local}-passo-{len(trace)}.png")
    last = check_frame(game, local, frames)
    print(local, game.position(), trace, last, game.unlocked(), flush=True)
    picture(core).save(out / f"{local}-fala.png")
    assert not game.unlocked()
    assert sum(abs(a-b) for a,b in zip(last["player"], last["xy"])) == 1
    for _ in range(40):
        game.press(1, 2, 60)
        if core.read32(0x030067D8) == 0x080853FD:
            break
    else:
        raise ValueError((local, "batalha ausente", game.position()))
    assert core.read16(0x0200081A) == trainer, (local, core.read16(0x0200081A))
    return dict(first=before, last=last, trainer=trainer, path=trace)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("games", "bridge", "proof"):
        p.add_argument(key, type=Path)
    p.add_argument("ed", choices=("Normal", "Hard"))
    p.add_argument("--abordagens", action="store_true")
    p.add_argument("--v13", action="store_true", help="Usar o par lunar do #233")
    a = p.parse_args()
    rom = a.games.resolve() / f"Pokemon-Journey-Gen1-4-{a.ed}.gba"
    raw = rom.read_bytes()
    pack = PACK.parent / "gen1-4-lavender-lunar" if a.v13 else PACK
    assert sha(raw) == json.loads((pack / "manifest.json").read_bytes())[a.ed]["rom_sha256"]
    frames = [raw[i:i + 256] for i in range(START, END, 256)]
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    out = a.proof / a.ed / "retorno"
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as td, ZipFile(ROOT / "Aqui/integracao-ia1-pos-210/provas/saves.zip") as archive:
        folder = Path(td)
        start = folder / "pallet.sav"
        start.write_bytes(archive.read(f"{a.ed}/Pallet.sav"))
        report = {}
        for local in (5, 3):
            game = Regional(core, rom, start, folder, FIELD)
            game.inputs, game.steps, game.meta = [], [], {}
            try:
                game.fast_text()
                report[local] = approach(game, local, frames, out)
            finally:
                core.stop()
        (out / "encontros.json").write_text(json.dumps(report, indent=2) + "\n")
        if a.abordagens:
            return
        base = out.parent / "antes"
        old = json.loads((base / "data.json").read_bytes())
        report = {}
        for g, n, local in inventory(raw):
            key = f"{g}-{n}-{local}"
            seed = base / f"{key}.sav"
            visits = old["cases"][key]["visits"]
            assert sha(seed.read_bytes()) == visits["save"]
            game = Regional(core, rom, seed, folder, FIELD)
            game.inputs, game.steps, game.meta = [], [], {}
            try:
                assert game.location() == (g, n) and list(game.position()) == visits["continue"]["player"]
                first = check_frame(game, local, frames)
                picture(core).save(out / f"{key}.png")
                walk(game, -1)
                walk(game, 1)
                last = check_frame(game, local, frames)
                assert first["player"] == last["player"]
                report[key] = dict(save=visits["save"], first=first, last=last)
            finally:
                core.stop()
        (out / "saves.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
