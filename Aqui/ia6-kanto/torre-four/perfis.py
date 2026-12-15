"""After declining a port duel, check eleven locations with the same progress."""

import argparse
import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from campo_rival import A, FOUR, TOWER, shot
from visitas import PORTS, Regional, FIELD, digest
from cenas import SCENES


def profile(core, ed, rom, folder, home, hero):
    output = folder / ed / f"{home}-{hero}"
    origin = json.loads((output / "record.json").read_bytes())
    key = PORTS[(hero - 2) % 4][0]
    save = output / f"{key}.sav"
    assert digest(save) == next(r["save"] for r in origin["visits"] if r["site"] == key)
    assert origin["rom"] == digest(rom)
    dest = output / "nativas"
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory() as temp:
        g = Regional(core, rom.resolve(), save, Path(temp), FIELD)
        g.output, g.inputs, g.steps, g.meta = (
            dest,
            [],
            [],
            dict(rom=digest(rom), save=digest(save), profile=output.name),
        )
        try:
            before = g.progress()
            assert (
                before["insignias"] == [0, 0, 0]
                and before["protagonista"] == hero
                and before["texto"] == 2
            )
            for label, loc, xy, actor in SCENES:
                assert g.unlocked()
                try:
                    g.warp(loc, *xy)
                except AssertionError:
                    # warp() expects control after 210 frames. Wait for fades or
                    # automatic map scripts, then check position and input below.
                    core.frames(360, 0)
                core.frames(100, 0)
                assert g.location() == loc and g.position() == xy and g.progress() == before
                row = shot(g, label)
                row["local"] = actor
                row["present"] = str(actor) in row["actors"]
                assert not core.read16(core.read32(0x030052D0) + 0x9A)
                assert all(
                    core.read16(a + 4) != 0x3EFD
                    for a in range(0x02001590, 0x02001590 + 16 * 36, 36)
                    if core.read8(a) & 1
                )
                assert not row["present"]
                if label == "silph":
                    assert not row["free"]
                    g.press(A, 2, 440)
                    assert g.unlocked() and g.location() == (35, 47) and g.position() == (8, 18)
                elif label == "four":
                    assert not row["free"] and not row["ilha"]
                    g.press(A, 2, 145)
                    shot(g, "nome-ilha")
                    g.chat()
                    assert g.unlocked() and g.var(0x4186) == 1 and g.flag(0x1931)
                    g.locate(TOWER, (15, 5))
                    assert "1" not in g.actors()
                    g.locate(FOUR, (7, 25))
                    assert "10" not in g.actors() and g.progress() == before
                    shot(g, "retorno")
                else:
                    assert row["free"]
            g.write()
        finally:
            core.stop()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("bridge", "roms", "out"):
        cli.add_argument(key, type=Path)
    cli.add_argument("ed", choices=("Normal", "Hard"))
    cli.add_argument("--one", help="Single profile, e.g. 02-2")
    args = cli.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for h in ("02", "18"):
        for player in (2, 1, 3, 4):
            if args.one and args.one != f"{h}-{player}":
                continue
            profile(
                core,
                args.ed,
                args.roms / f"Pokemon-Journey-Gen1-4-{args.ed}.gba",
                args.out,
                h,
                player,
            )
