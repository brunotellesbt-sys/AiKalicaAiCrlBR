"""Native 115 camera comparison. Start both recordings from the same cold SAVE."""

import ctypes
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from foz_viagem import Crossing, FIELD, bridge, digest
from travessias import image, grid_word, AVATAR
from runpy import run_path

builder = run_path(str(Path(__file__).resolve().with_name("montar.py")))
PARENT, PILOT, ROOT = (builder[k] for k in ("PARENT", "PILOT", "ROOT"))
from hooks import call


def record(core, rom, seed, directory):
    directory.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        game = Crossing(core, rom, seed, Path(tmp), FIELD)
        events = []

        def snap():
            buf = BytesIO()
            image(core).save(buf, format="PNG")
            data = buf.getvalue()
            sha = digest(data)
            path = directory / (sha + ".png")
            if not path.exists():
                path.write_bytes(data)
            return sha

        def check(p):
            assert game.pos() == p and game.unlocked()
            assert core.read8(AVATAR) & 31 == 8
            # Movement still sees an undefined cell in the outer apron.
            assert grid_word(core, -1, p[3]) == 0x3FF

        try:
            pos = (96, 7, 0, 39)
            check(pos)
            for key, goal in [
                (128, (0, 30, 0, 0)),
                (128, (0, 30, 0, 1)),
                (128, (0, 30, 0, 2)),
                (64, (0, 30, 0, 1)),
                (64, (0, 30, 0, 0)),
                (64, (96, 7, 0, 39)),
            ]:
                for turn in range(2):
                    border = goal[:2] != pos[:2]
                    shots = [snap()]
                    for i in range(90):
                        core.frames(1, key if i == 0 else 0)
                        if border or i == 89:
                            shots.append(snap())
                    end = game.pos()
                    assert end in (pos, goal)
                    check(end)
                    events.append(dict(start=pos, stop=end, key=key, held=1, idle=89, frames=shots))
                    if end == goal:
                        pos = end
                        break
                else:
                    raise RuntimeError(("blocked", pos, goal))
            # A visual reef cannot provide a new exit to the west.
            game.c.frames(45, 32)
            game.c.frames(45, 0)
            check(pos)
            report = dict(
                rom=digest(rom.read_bytes()),
                seed=digest(seed.read_bytes()),
                events=events,
                west=dict(start=pos, stop=game.pos(), key=32, held=45, idle=45, frame=snap()),
            )
            (directory / "camera.json").write_text(json.dumps(report, indent=1) + "\n")
        finally:
            core.stop()


def main(lib, inputs, tours, output):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    core = bridge(Path(lib))
    core.read32.restype = ctypes.c_uint32
    for ed in PILOT:
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        base = (ROOT / "roms" / name).read_bytes()
        rom = Path(inputs).resolve() / name
        data = rom.read_bytes()
        assert digest(base) == PARENT[ed] and digest(data) == PILOT[ed]
        site = 0x151786
        assert data[site : site + 4] == call(0x4F3B00, site)
        seed = Path(tours).resolve() / ed / "oeste/canal-75.sav"
        dest = Path(output) / ed
        with TemporaryDirectory() as tmp:
            # Negative control, with the parent's four original dispatch bytes.
            # The experiment does not alter either input ROM or the battery.
            ctrl = Path(tmp) / name
            ctrl.write_bytes(data[:site] + base[site : site + 4] + data[site + 4 :])
            record(core, ctrl, seed, dest / "controle")
        record(core, rom, seed, dest / "foz")
        print(ed, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
