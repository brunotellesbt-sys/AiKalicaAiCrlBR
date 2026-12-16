"""Journey with a level-five starter. Keep each unsuccessful attempt and its inputs."""

import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from foz_viagem import (
    Campaign,
    Coast,
    Crossing,
    FIELD,
    PARTY,
    REVERSE,
    RIVER,
    ROUTES,
    badges,
    battery,
    bridge,
    digest,
    members,
    routes,
    slots,
)
from travessias import Voyage


class Starter(Crossing):
    def travel(self, path):
        Voyage.travel(self, path)


def check(core, rom, ed, case, out):
    seed = battery(ed, case)
    data = rom.read_bytes()
    coast, table = Coast(data), Campaign(rom).symbols()
    pos = RIVER
    plan = routes(coast)
    legs = {}
    for name, path in plan.items():
        legs[name] = (path, ROUTES[name][1])
        legs["volta-" + name] = ("".join(REVERSE[k] for k in reversed(path)), RIVER)
    out.mkdir(parents=True)
    log = []
    step = 0
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "origem.sav"
        for leg, (path, end) in legs.items():
            while path:
                part = path[:56]
                source.write_bytes(seed)
                start = pos
                for attempt in range(16):
                    folder = out / f"{step:04}-{attempt:02}"
                    folder.mkdir()
                    game = Starter(core, rom, source, Path(tmp), FIELD)
                    game.table, game.coast = table, coast
                    game.out, game.track, game.buttons, game.steps = folder, [], [], []
                    game.files, game.saves, game.atlas = {}, {}, {}
                    try:
                        game.observe(start)
                        assert badges(game) == [0, 0, 0]
                        team = members(core)
                        assert list(team[0][:2]) == [7, 5]
                        game.press(0, 1, 17 + attempt * 23)
                        game.snap("inicio")
                        try:
                            game.travel(part)
                        except AssertionError:
                            if core.read8(0x02000148) != 2 or game.location() != (38, 0):
                                raise
                            result = "derrota"
                        else:
                            hp = core.read16(PARTY + 86)
                            status = core.read32(PARTY + 80)
                            result = "recuo" if hp < 16 or status else "salvo"
                        game.press(0, 1, 149)
                        game.snap("fim")
                        entry = dict(
                            start=step,
                            attempt=attempt,
                            leg=leg,
                            source=digest(seed),
                            status=result,
                            stop=game.pos(),
                            hp=core.read16(PARTY + 86),
                            team=team,
                            track=game.track,
                            steps=game.steps,
                            inputs=game.buttons,
                            files=game.files,
                            atlas=game.atlas,
                            saves=game.saves,
                        )
                        if result == "salvo":
                            pos = game.pos()
                            if len(part) == len(path):
                                assert pos == end
                                game.chart(leg)
                            game.resume("viagem")
                            assert badges(game) == [0, 0, 0]
                            new = (folder / "viagem.sav").read_bytes()
                            assert slots(new)[0] == slots(seed)[1]
                            seed = new
                            path = path[len(part) :]
                            step += len(part)
                        log.append(entry)
                        print(ed, case, step, result, game.pos(), flush=True)
                        (folder / "etapa.json").write_text(json.dumps(entry, indent=1) + "\n")
                        if result == "salvo":
                            break
                    finally:
                        core.stop()
                else:
                    raise AssertionError(("no safe return", step, start))
    assert pos == RIVER and step == 2 * sum(map(len, plan.values()))
    (out / "percurso.json").write_text(
        json.dumps(
            dict(
                rom=digest(data),
                routes=plan,
                steps=step,
                attempts=len(log),
                saved=sum(e["status"] == "salvo" for e in log),
            ),
            indent=1,
        )
        + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    library, inputs, output, ed, case = sys.argv[1:]
    assert ed in ("Normal", "Hard") and case in ("sem", "com")
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    rom = Path(inputs).resolve() / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    check(core, rom, ed, case, Path(output) / ed / case)
