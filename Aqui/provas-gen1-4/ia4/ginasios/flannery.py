"""Play Lavaridge by controller and verify its two floors on the new ROMs."""

import json
import tempfile
from pathlib import Path

from percorrer import capture, change_map, finish_battle, place_outside
from revisao import MANIFEST, Run, circuit, field_ready, options
from test_counter import POCKETS, CounterTest

TOWN, GYM, BASEMENT = (0, 12), (4, 1), (4, 2)
TRAINER, BADGE, TM_FLAG, TM = 0x60C, 0xB60, 0xA8, 0x277
WELLS = [
    ("ULLLLUUUUUUUUL", BASEMENT, (8, 9)),
    ("DDDDDDDLLDLLLLLL", GYM, (1, 17)),
    ("ULUUUUUU", BASEMENT, (0, 10)),
    ("UUUU", GYM, (1, 6)),
    ("UURU", BASEMENT, (2, 3)),
    ("RRRRU", GYM, (8, 2)),
    ("RRDDDD", BASEMENT, (10, 6)),
    ("DDDDRRD", GYM, (13, 12)),
]
BUTTONS = {"U": "up", "D": "down", "L": "left", "R": "right"}


def reward(run):
    return [run.flag(f) for f in (TRAINER, BADGE, TM_FLAG)] + [
        sum(q for i, q in CounterTest(run).slots(2) if i == TM)
    ]


def rematch(run):
    # Only alter the disposable copy before approaching the outside door.
    c = run.c
    assert reward(run) == [True, True, True, 1]
    for flag in (TRAINER, BADGE, TM_FLAG):
        byte = c.read32(0x030052CC) + 0x1E30 + flag // 8
        c.write8(byte, c.read8(byte) & ~(1 << (flag % 8)))
    items = CounterTest(run).slots(2)
    items.remove((TM, 1))
    items.append((0, 0))
    base = c.read32(POCKETS + 16)
    key = c.read16(c.read32(0x030052D0) + 0xB4)
    for j, (item, qty) in enumerate(items):
        c.write16(base + 4 * j, item)
        c.write16(base + 4 * j + 2, qty ^ key)
    assert reward(run) == [False, False, False, 0]
    opt = c.read32(0x030052D0) + 0x14
    c.write16(opt, (c.read16(opt) & ~7) | 2 | 0x200 | 0x400)


def journey(run, out, tmp):
    c = run.c
    assert circuit(run) == 0x6D4F
    run.initial_party = bytes(c.read8(0x020365CC + i) for i in range(600))
    rematch(run)
    place_outside(run, TOWN, 5, 16, dialogue=True)
    change_map(run, 64, GYM)
    assert run.position() == (13, 18)
    capture(c).save(out / "entrada.png")
    route = []
    for steps, room, landing in WELLS:
        for direction in steps:
            run.walk(BUTTONS[direction], 1)
            c.frames(40, 0)
        well = run.position()
        c.frames(520, 0)
        assert run.unlocked() and (run.location(), run.position()) == (room, landing), (
            steps,
            run.location(),
            run.position(),
        )
        route.append({"controls": steps, "well": well, "map": room, "landing": landing})
        print(steps, well, room, landing, flush=True)
        if landing == (2, 3):
            run.walk("right", 1)
            run.save_continue(tmp / "basement.sav")
            assert run.location() == BASEMENT and run.position() == (3, 3)
            capture(c).save(out / "subsolo.png")
    run.walk("up", 2)
    assert run.position() == (13, 10) and 1 in run.visible()
    run.save_continue(tmp / "gym.sav")
    assert run.location() == GYM and run.position() == (13, 10) and 1 in run.visible()
    assert reward(run) == [False, False, False, 0]
    run.press(64, hold=2, wait=55)
    capture(c).save(out / "flannery.png")
    run.press(1, wait=70)
    finish_battle(run)
    assert reward(run) == [True, True, True, 1]
    run.walk("down", 7)
    assert run.position() == (13, 18)
    run.press(128, hold=11, wait=520)
    assert run.location() == TOWN and run.position() == (5, 16)
    capture(c).save(out / "saida.png")
    assert field_ready(run, dialogue=True)
    run.save_continue(tmp / "town.sav")
    assert (
        run.location() == TOWN
        and run.position() == (5, 16)
        and reward(run) == [True, True, True, 1]
    )
    assert circuit(run) == 0x6D4F
    capture(c).save(out / "volta.png")
    return {
        "wells": route,
        "save_continue": [(BASEMENT, [3, 3]), (GYM, [13, 10]), (TOWN, run.position())],
        "trainer_flag": TRAINER,
        "badge": BADGE,
        "tm_flag": TM_FLAG,
        "tm": TM,
        "after_continue": reward(run),
    }


def main():
    args, core, _ = options()
    out = args.output / "lavaridge"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        run = Run(
            core, args.rom.resolve(), args.output / "circuito.sav", tmp, 0x081A7A31
        )
        try:
            result = journey(run, out, tmp)
            result.update(
                edition=args.edition, rom_sha256=MANIFEST[args.edition]["target"]
            )
            (out / "percurso.json").write_text(json.dumps(result, indent=2) + "\n")
        finally:
            core.stop()


if __name__ == "__main__":
    main()
