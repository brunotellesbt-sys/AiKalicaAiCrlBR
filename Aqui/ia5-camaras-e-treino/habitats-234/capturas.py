"""Field encounters from movement, capture with a supplied ball, battery boot and return."""

import argparse
from pathlib import Path
import json
import tempfile

from area_234 import bridge, digest, game, ROOT
from provas import FIELD, Run, Services, DEX, BAG, BAG_POCKET, end_without_catching
from testar import BATTLE, ACTION, screen, fingerprint, stock_ball

from trechos import LANES, LUNAR

KEYS = {-1: 32, 1: 16}


def throw(run):
    run.press(16, wait=15)
    run.press(1, wait=200)
    assert run.c.read32(0x030067D8) == BAG
    for _ in range(8):
        if run.c.read8(BAG_POCKET) == 1:
            break
        run.press(16, wait=150)
    else:
        raise AssertionError("Bolso de bolas")
    for _ in range(3):
        run.press(64, wait=30)
    run.press(1, wait=110)
    run.press(1, wait=760)
    for _ in range(42):
        if run.unlocked():
            break
        run.press(2, wait=100)
    assert run.unlocked() and run.c.read8(0x02000148) == 7


def step(run, sign):
    x, y = run.position()
    for _ in range(35):
        run.c.frames(1, KEYS[sign])
        if run.position() != (x, y):
            break
    run.c.frames(42, 0)
    if run.position() == (x, y) and not run.unlocked():
        # An encounter may already have started on the previous square.
        for _ in range(100):
            if run.c.read32(0x030067D8) == BATTLE:
                return False
            run.c.frames(8, 0)
    assert run.position() == (x + sign, y), (
        run.location(),
        x,
        y,
        sign,
        run.position(),
        hex(run.c.read32(0x030067D8)),
        run.unlocked(),
    )
    return True


def inputs(ed, name, lunar):
    rom, seed = game(ed)
    if name in LUNAR:
        if lunar is None:
            raise ValueError("Pass the isolated #233 folder")
        rom = lunar / rom.name
        if name == "lua-inicio":
            seed = ROOT / f"Aqui/provas-ia2-gen1-4/Route106-Luffy1-{ed}-atalho.sav"
    return rom, seed


def catch(c, ed, name, folder, lunar=None):
    rom, seed = inputs(ed, name, lunar)
    mid, wet, left, y, right = (LUNAR if name in LUNAR else LANES)[name]
    loc = divmod(mid, 256)
    print(ed, name, flush=True)
    with tempfile.TemporaryDirectory() as temp:
        run = Run(c, rom, seed, Path(temp), FIELD)
        try:
            svc = Services(run)
            opts = c.read32(0x030052D0) + 30
            c.write8(opts, (c.read8(opts) & ~7) | 2)
            assert c.read8(opts) & 7 == 2
            try:
                run.warp(loc, left, y)
            except AssertionError:
                # Scott can call on entry to Slateport. Let the dialogue finish.
                assert name == "Slateport" and run.location() == loc
                for _ in range(90):
                    if run.unlocked():
                        break
                    run.press(2, wait=80)
                assert run.position() == (left, y) and run.unlocked()
            c.frames(120, 0)
            assert run.unlocked() and bool(c.read8(0x02001560) & 8) == bool(wet), (
                run.position(),
                c.read8(0x02001560),
            )
            stock_ball(run)
            phase = svc.native(0x081799CC)
            assert phase == (0 if name == "lua-inicio" else 2)
            assert svc.native(0x08179D3C, wet)

            def photo(tag):
                screen(c).save(folder / f"{name}-{tag}.png")

            photo("inicio")
            sign = 1
            path = []
            for _ in range(1600):
                if c.read32(0x030067D8) == BATTLE:
                    break
                if not run.unlocked():
                    run.press(2, wait=32)
                    continue
                x, yy = run.position()
                assert yy == y and left <= x <= right
                if x == right:
                    sign = -1
                elif x == left:
                    sign = 1
                if step(run, sign):
                    path.append(run.position()[0])
            else:
                raise AssertionError(("sem encontro", name, len(path)))
            pos = run.position()
            c.frames(500, 0)
            for _ in range(75):
                if fingerprint(run, (154, 126, 233, 151)) == ACTION:
                    break
                run.press(1, wait=45)
            else:
                raise AssertionError("menu")
            dex = c.read16(0x02000460)
            print("wild", dex, pos, len(path), flush=True)
            photo("encontro")
            throw(run)
            c.frames(120, 0)
            assert run.unlocked() and svc.native(DEX, dex, 1)
            assert run.position() == pos and run.location() == loc
            photo("captura")
            sha = svc.save_and_continue(folder / f"{name}.sav")
            assert svc.native(DEX, dex, 1)
            assert bool(c.read8(0x02001560) & 8) == bool(wet)
            photo("continue")
            # Visit the far end and return to the start after the cold boot.
            back = []
            extras = []

            def resume():
                for _ in range(140):
                    if run.unlocked():
                        return
                    if c.read32(0x030067D8) == BATTLE:
                        c.frames(500, 0)
                        for _ in range(75):
                            if fingerprint(run, (154, 126, 233, 151)) == ACTION:
                                break
                            run.press(1, wait=45)
                        else:
                            raise AssertionError("menu na volta")
                        extras.append((run.position(), c.read16(0x02000460)))
                        end_without_catching(run, True)
                        c.frames(120, 0)
                    else:
                        c.frames(8, 0)
                raise AssertionError("retorno")

            for goal in (right, left):
                while run.position()[0] != goal:
                    assert run.unlocked() and len(back) < 40
                    if step(run, 1 if goal == right else -1):
                        back.append(run.position()[0])
                    resume()
                photo("leste" if goal == right else "volta")
            assert run.location() == loc and run.position() == (left, y) and run.unlocked()
            return dict(
                mapa=mid,
                agua=wet,
                fase=phase,
                especie=dex,
                inicio=[left, y],
                fim=[right, y],
                passos=path,
                batalha=pos,
                save=sha,
                retorno=back,
                extras=extras,
            )
        finally:
            c.stop()


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("lib", type=Path)
    arg.add_argument("ed", choices=["Normal", "Hard"])
    arg.add_argument("out", type=Path)
    arg.add_argument("--lua", type=Path)
    arg.add_argument("casos", nargs="*")
    a = arg.parse_args()
    c = bridge(a.lib)
    folder = a.out / a.ed / ("lua" if a.lua else "campo")
    folder.mkdir(parents=True, exist_ok=True)
    lanes = LUNAR if a.lua else LANES
    for name in a.casos or lanes:
        if name not in lanes:
            raise ValueError(name)
        row = catch(c, a.ed, name, folder, a.lua)
        rom, seed = inputs(a.ed, name, a.lua)
        row.update(rom=digest(rom.read_bytes()), semente=digest(seed.read_bytes()))
        (folder / f"{name}.json").write_text(json.dumps(row, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
