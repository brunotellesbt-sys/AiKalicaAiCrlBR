"""Limit all controller movement to the estuary and its two edited entrances."""

import ctypes
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "piloto"))
from foz_viagem import REVERSE


# Three-by-three west lip including the two old SAVE positions and
# the new 1x / 2x marker turn. Stop on the new north connection.
def edited(pos):
    g, m, x, y = pos
    if (g, m) == (96, 7):
        return 0 <= x < 22 and 0 <= y < 31
    return pos in (
        (0, 29, 0, 16),
        (0, 29, 1, 16),
        (0, 29, 1, 17),
        (0, 29, 1, 18),
        (0, 29, 0, 18),
        (92, 74, 24, 0),
    )


def local_path(coast):
    outward = "RDD" + "L" * 12 + "D" * 3 + "L" * 4 + "D" * 10
    return outward + "".join(REVERSE[k] for k in reversed(outward))


from foz_viagem import (
    Crossing,
    Coast,
    FIELD,
    RIVER,
    badges,
    battery,
    bridge,
    digest,
    Campaign,
    members,
    slots,
)
from travessias import Voyage, grid_word


class Encounter(Exception):
    """Leave the attempt at battle start, before any chance of leaving the test area."""


class Local(Crossing):
    def escape(self, label, start, key, border):
        raise Encounter

    def travel(self, path):
        for key in path:
            start = self.pos()
            if not edited(start) or not edited(self.coast.step(start, key)):
                raise ValueError(("outside edited area", start, key))
            Voyage.travel(self, key)

    def observe(self, expected, mode=8):
        if not edited(expected):
            raise ValueError(expected)
        super().observe(expected, mode)
        g, m, x, y = expected
        layout = self.c.read32(0x02001AA0)
        head = self.coast.pointer(self.coast.pointer(0x1516C90 + 4 * g) + 4 * m)
        assert layout == 0x08000000 + self.coast.pointer(head), (expected, hex(layout))
        # Check the actual neighbor in EWRAM before switching cameras.
        for key in ("U", "D", "L", "R"):
            to = self.coast.adjacent(expected, key)
            if to and to[:2] != expected[:2] and edited(to):
                dx, dy = dict(U=(0, -1), D=(0, 1), L=(-1, 0), R=(1, 0))[key]
                assert grid_word(self.c, x + dx, y + dy) == self.coast.word(to), (
                    expected,
                    key,
                    to,
                )


def run(core, rom, out, ed, case):

    pins = {
        k: v["rom_sha256"]
        for k, v in json.loads((HERE / "prototipo/manifest.json").read_text()).items()
    }
    data = rom.read_bytes()
    if digest(data) != pins[ed]:
        raise ValueError("wrong candidate")
    seed = battery(ed, case)
    flags = [0 if case in ("sem", "com") else 255] * 3
    coast = Coast(data)
    path = local_path(coast)
    pos = RIVER
    out.mkdir(parents=True)
    cursor = 0
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / "source.sav"
        for goal in (12, 24, 32, 40, 52, 64):
            file.write_bytes(seed)
            for attempt in range(16):
                folder = out / f"{cursor:03}-{attempt:02}"
                folder.mkdir()
                game = Local(core, rom, file, Path(tmp), FIELD)
                try:
                    game.out, game.coast, game.table = (
                        folder,
                        coast,
                        Campaign(rom).symbols(),
                    )
                    game.buttons, game.steps, game.track = [], [], []
                    game.files, game.saves, game.atlas = {}, {}, {}
                    game.observe(pos)
                    assert badges(game) == flags
                    team = members(core)
                    if case in ("sem", "com"):
                        assert tuple(team[0][0:2]) == (7, 5)
                        assert (127 in team[0][2]) == (case == "com")
                    game.press(0, 1, 20 + attempt * 17)
                    game.snap("inicio")
                    log = dict(
                        rom=pins[ed],
                        start=cursor,
                        attempt=attempt,
                        seed=digest(seed),
                        team=team,
                        track=game.track,
                        inputs=game.buttons,
                        steps=game.steps,
                        atlas=game.atlas,
                        saves=game.saves,
                        files=game.files,
                    )
                    try:
                        for n in range(cursor, goal):
                            game.travel(path[n])
                            step = min(n + 1, len(path) - (n + 1))
                            if step in (
                                3,
                                4,
                                5,
                                10,
                                11,
                                12,
                                13,
                                14,
                                17,
                                18,
                                19,
                                20,
                                25,
                                30,
                                31,
                            ):
                                game.snap(f"campo-{n + 1}")
                            if step in (4, 5, 31, 32):
                                for phase in range(8):
                                    game.press(0, 1, 7)
                                    game.snap(f"agua-{n + 1}-{phase}")
                            if step in (3, 4, 5, 10, 11, 12, 18, 19, 20, 21, 22, 31):
                                game.chart(f"gps-{n + 1}")
                    except Encounter:
                        log["status"] = "encontro"
                    else:
                        pos = game.pos()
                        if goal in (32, 64):
                            assert pos == ((92, 74, 24, 0) if goal == 32 else RIVER)
                            game.press(0, 1, 100)
                            game.chart("borda")
                        game.resume("local")
                        assert badges(game) == flags
                        new = (folder / "local.sav").read_bytes()
                        assert slots(new)[0] == slots(seed)[1]
                        seed = new
                        cursor = goal
                        log["status"] = "salvo"
                    (folder / "registro.json").write_text(
                        json.dumps(log, indent=1) + "\n"
                    )
                    print(ed, case, cursor, attempt, log["status"], flush=True)
                    if cursor == goal:
                        break
                finally:
                    core.stop()
            else:
                raise ValueError(("encounters", cursor))
    assert pos == RIVER and cursor == len(path)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    lib, inputs, out, ed, case = sys.argv[1:]
    assert ed in ("Normal", "Hard") and case in ("sem", "com", "oeste", "volta")
    core = bridge(Path(lib))
    core.read32.restype = ctypes.c_uint32
    run(
        core,
        Path(inputs).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba",
        Path(out) / ed / case,
        ed,
        case,
    )
