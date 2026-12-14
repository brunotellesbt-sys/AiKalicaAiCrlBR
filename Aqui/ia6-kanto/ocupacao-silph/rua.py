"""Walk across Saffron and back. Sweep the original 14 actors in each phase."""

import argparse
import ctypes
from pathlib import Path

from continuidade import A, CITY, DOWN, LEFT, UP, execute, record, reload
from visitas import RIGHT


def active(g):
    obj = [j for j in range(0x02001590, 0x02001590 + 36 * 16, 36) if g.c.read8(j) & 1]
    ids = [g.c.read8(j + 8) for j in obj]
    assert len(ids) == len(set(ids))
    return {i for i in ids if 1 <= i <= 14}


def crossing(g):
    g.locate(CITY, (10, 27))
    start = g.progress()
    assert not g.flag(0x181B)
    record(g, "oeste")
    route = [(RIGHT, 6), (DOWN, 6), (RIGHT, 35), (UP, 6), (RIGHT, 5)]
    back = {LEFT: RIGHT, RIGHT: LEFT, UP: DOWN, DOWN: UP}
    vectors = {LEFT: (-1, 0), RIGHT: (1, 0), UP: (0, -1), DOWN: (0, 1)}
    for phase, steps in [("ida", route), ("volta", [(back[k], n) for k, n in reversed(route)])]:
        for i, (key, count) in enumerate(steps):
            dx, dy = vectors[key]
            for _ in range(count):
                x, y = g.position()
                g.press(key, 12, 22)
                if not g.unlocked():
                    record(g, f"pokenav-{phase}-{x}-{y}")
                    g.chat()
                assert g.location() == CITY and g.position() == (x + dx, y + dy) and g.unlocked(), (
                    x,
                    y,
                    g.position(),
                )
                assert not active(g) & set(range(1, 9))
            record(g, f"{phase}-{i+1}")
        assert g.position() == ((56, 27) if phase == "ida" else (10, 27))
        if phase == "ida":
            reload(g, "leste-continue")
    assert g.progress() == start and not g.flag(0x181B)


def survey(g, phase):
    expected = set(range(1, 9)) if phase == "durante" else set(range(9, 15))
    seen = set()
    for i, point in enumerate([(24, 16), (43, 17), (26, 26), (33, 33), (44, 23), (33, 40)]):
        g.locate(CITY, point)
        g.c.frames(80, 0)
        ids = active(g)
        assert ids <= expected, ids
        seen.update(ids)
        record(g, f"area-{i+1}")
        if point == (44, 23) and phase != "durante":
            g.press(UP, 1, 22)
            g.press(A, 2, 120)
            assert not g.unlocked()
            record(g, "conversa")
            g.chat()
    assert seen == expected, (seen, expected)
    if phase == "durante":
        g.locate(CITY, (32, 32))
        assert g.actors()["6"] == [32, 31]
        g.press(UP, 1, 22)
        g.press(A, 2, 160)
        assert not g.unlocked()
        record(g, "guarda")
        g.chat()
        assert g.unlocked() and g.location() == CITY
    assert g.flag(0x181B) == (phase == "depois")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("bridge", "roms", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    args = parser.parse_args()
    ed = args.edition
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    rom = args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    execute(core, rom, args.out / ed / "travessia", ed, "A/vinte/insignia-20", crossing)
    for phase, seed in [
        ("antes", "A/vinte/insignia-20"),
        ("durante", "A/vinteum/reencontro-2"),
        ("depois", "A/silph/silph"),
    ]:
        execute(core, rom, args.out / ed / phase, ed, seed, lambda g: survey(g, phase))
