"""Re-enter cleared gyms from their exterior saves. Use every other marked aisle."""

import argparse
import ctypes
import itertools
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from jogar import DOWN, RIGHT, SPECS, UP, Run, capture, change_map, move_to
from plantas import layout, steps

# Replace the original turns on one side of the island with their counterparts.
AISLES = {
    0: {(13, 32): (27, 32), (13, 36): (27, 36), (7, 36): (33, 36), (7, 26): (33, 26)},
    4: {(31, 29): (15, 29), (31, 18): (15, 18)},
    7: {
        (29, 46): (21, 46),
        (29, 41): (21, 41),
        (21, 31): (29, 31),
        (21, 33): (29, 31),
        (15, 33): (29, 31),
        (15, 26): (29, 26),
    },
}


def secondary(i):
    turns = (AISLES[i].get(p, p) for p in SPECS[i][3])
    return [t for t, _ in itertools.groupby(turns)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("rom", "bridge", "runs"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    out = a.runs / "alternativas"
    out.mkdir(exist_ok=True)
    digest = sha256(a.rom.read_bytes()).hexdigest()
    for i, changes in AISLES.items():
        record = json.loads((a.runs / "percurso" / f"{i}-route.json").read_text())
        assert digest == record["rom_sha256"]
        battery = a.runs / "percurso" / f"{i}-volta.sav"
        path = secondary(i)
        assert set(steps(path)) <= layout(i)[1]
        with TemporaryDirectory() as td:
            game = Run(core, a.rom.resolve(), battery, Path(td), 0x081A7A31)
            try:
                outside = game.location()
                assert outside == tuple(record["exterior"])
                assert game.position() == tuple(record["returned"])
                change_map(game, RIGHT if i == 7 else UP, (87, i))
                for j, point in enumerate(path[1:]):
                    move_to(game, point)
                    if point in changes.values():
                        capture(core).save(out / f"{i}-{j}.png")
                assert game.position() == path[-1] and 1 in game.visible()
                for point in reversed(path[1:-1]):
                    move_to(game, point)
                move_to(game, (path[0][0], path[0][1] - 1))
                change_map(game, DOWN, outside)
                assert game.flag(0x1040 + i) and game.flag(0x1048 + i)
                (out / f"{i}.json").write_text(
                    json.dumps(
                        {
                            "sha256": digest,
                            "path": path,
                            "returned": game.position(),
                            "start_save": sha256(battery.read_bytes()).hexdigest(),
                        },
                        indent=2,
                    )
                    + "\n"
                )
                print(SPECS[i][0], game.position())
            finally:
                core.stop()


if __name__ == "__main__":
    main()
