"""Limit all controller movement to the estuary and its two edited entrances."""

import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from caminho_foz import HERE, edited, route

sys.path.insert(0, str(HERE.parents[1] / "provas-gen1-4/ia3/rota114/piloto"))
from foz_viagem import (
    FIELD,
    RIVER,
    Campaign,
    Coast,
    Crossing,
    badges,
    battery,
    bridge,
    digest,
    members,
    slots,
)
from travessias import Voyage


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
            if len(self.steps) % 5 == 0:
                self.snap(f"campo-{len(self.steps)}")

    def observe(self, expected, mode=8):
        if not edited(expected):
            raise ValueError(expected)
        super().observe(expected, mode)


def run(core, rom, out, ed, case):

    manifest = HERE.parents[2] / "mods/hoenn/gen1-4-foz/manifest.json"
    pins = {k: v["rom_sha256"] for k, v in json.loads(manifest.read_bytes()).items()}
    data = rom.read_bytes()
    if digest(data) != pins[ed]:
        raise ValueError("ROM da foz divergente")
    seed = battery(ed, case)
    coast = Coast(data)
    lane = 3 if case == "sem" else 4
    path = route(coast, lane)
    half = len(path) // 2
    marks = [3 if lane == 4 else 2, 28, 53, 72, 94, half]
    pos = RIVER
    out.mkdir(parents=True)
    cursor = 0
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / "source.sav"
        for goal in marks + [2 * half - n for n in (*reversed(marks[:-1]), 0)]:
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
                    assert badges(game) == [0] * 3
                    team = members(core)
                    assert tuple(team[0][0:2]) == (7, 5)
                    assert (127 in team[0][2]) == (case == "com")
                    game.press(0, 1, 20 + attempt * 17)
                    game.snap("inicio")
                    log = {
                        "rom": pins[ed],
                        "start": cursor,
                        "attempt": attempt,
                        "seed": digest(seed),
                        "team": team,
                        "track": game.track,
                        "inputs": game.buttons,
                        "steps": game.steps,
                        "atlas": game.atlas,
                        "saves": game.saves,
                        "files": game.files,
                    }
                    try:
                        game.travel(path[cursor:goal])
                    except Encounter:
                        log["status"] = "encontro"
                    else:
                        pos = game.pos()
                        if goal in (half, len(path)):
                            assert pos == ((92, 69, lane, 0) if goal == half else RIVER)
                            game.press(0, 1, 100)
                        game.press(0, 1, 50)
                        game.chart("atlas")
                        game.resume("local")
                        assert badges(game) == [0] * 3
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
    assert ed in ("Normal", "Hard") and case in ("sem", "com")
    core = bridge(Path(lib))
    core.read32.restype = ctypes.c_uint32
    run(
        core,
        Path(inputs).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba",
        Path(out) / ed / case,
        ed,
        case,
    )
