"""Native Tower approaches, Four Island arrivals and old batteries on mGBA."""

import argparse
import ctypes
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ocupacao-silph"))
from continuidade import A, UP, LEFT, DOWN, PARTY, execute, record, reload
from visita import RIGHT, terrain
from visitas import digest

TOWER = (35, 89)
FOUR = (37, 15)
LAVENDER = (37, 4)
PATHS = {
    "casa": ((67, 3), (4, 6), DOWN, (24, 15)),
    "porto": ((76, 53), (11, 13), DOWN, (4, 34)),
    "surf": ((92, 20), (7, 6), RIGHT, (0, 35)),
}


def shot(g, key):
    data = record(g, key)
    data.update(
        torre=g.var(0x415D),
        ilha=g.var(0x4186),
        ocultos=[g.flag(0x182E), g.flag(0x1931)],
        surf=g.surfing(),
    )
    ids = [
        g.c.read8(j + 8) for j in range(0x02001590, 0x02001590 + 16 * 36, 36) if g.c.read8(j) & 1
    ]
    assert len(ids) == len(set(ids))
    return data


def upgrade(g, rom):
    save = g.folder / "legado.sav"
    sha = g.save_continue(save)
    state = g.progress(), g.location(), g.position(), g.var(0x415D), g.var(0x4186)
    g.c.stop()
    g.rom = rom.resolve()
    g.boot(save)
    g.c.frames(100, 0)
    assert g.unlocked()
    assert state == (g.progress(), g.location(), g.position(), g.var(0x415D), g.var(0x4186))
    row = shot(g, "atualizado")
    row.update(save=sha, candidate=digest(rom))


def island(g, route, upgrade_to=None):
    location, point, direction, exit_point = PATHS[route]
    g.locate(location, point)
    assert not g.var(0x4186)
    shot(g, "partida")
    for _ in range(2):
        g.press(direction, 12, 265)
        if g.location() == FOUR:
            break
    assert g.location() == FOUR and not g.unlocked()
    shot(g, "inicio")
    g.press(A, 2, 145)
    shot(g, "fala")
    g.chat()
    g.c.frames(90, 0)
    shot(g, "despedida")
    assert g.var(0x4186) == 1 and g.location() == FOUR and g.position() == exit_point
    if route == "surf":
        assert g.surfing()
    if not upgrade_to:
        assert g.flag(0x1931)
        reload(g, "continue")
        if route == "surf":
            g.press(LEFT, 12, 240)
            assert g.location() == location and g.surfing()
            shot(g, "volta")
            g.press(RIGHT, 12, 240)
            assert g.location() == FOUR and g.unlocked() and g.position() == exit_point
        else:
            g.walk(RIGHT)
            g.press(UP, 12, 320)
            assert g.location() == location and g.unlocked()
            shot(g, "volta")
            g.press(DOWN, 12, 320)
            assert (
                g.location() == FOUR
                and g.unlocked()
                and g.position() == (exit_point[0] + 1, exit_point[1])
            )
        shot(g, "reentrada")
    g.locate(LAVENDER, (18, 7))
    g.locate(FOUR, (7, 25))
    row = shot(g, "praia")
    assert ("10" in row["actors"]) == bool(upgrade_to)
    if upgrade_to:
        upgrade(g, upgrade_to)
    assert g.var(0x4186) == 1 and g.flag(0x1931) and "10" not in g.actors()
    if route == "casa":
        terrain(g)
    g.walk(RIGHT)
    shot(g, "passagem")
    assert g.position() == (8, 25) and g.unlocked()


def challenge(g, side, lose=False):
    point, key, trigger = ((18, 5), LEFT, (17, 5)) if side == "leste" else ((16, 7), UP, (16, 6))
    g.locate(TOWER, point)
    assert not g.var(0x415D) and "1" not in g.actors()
    if lose:
        for i in range(6):
            g.c.write16(PARTY + 100 * i + 86, int(i == 1))
    g.press(key, 12, 245)
    tag = "derrota" if lose else "encontro"
    shot(g, tag)
    assert g.position() == trigger and g.actors()["1"] == [16, 5] and not g.unlocked()
    battle = g.fight(tag)
    assert battle["treinador"] == 1185 and battle["resultado"] == (2 if lose else 1)
    assert g.var(0x415D) == int(not lose)
    shot(g, tag + "-saida")


def tower(g, side, upgrade_to=None):
    g.locate(LAVENDER, (18, 7))
    shot(g, "entrada")
    g.press(UP, 12, 380)
    assert g.location() == (35, 88) and g.position() == (11, 18)
    shot(g, "terreo")
    g.locate((35, 88), (17, 9))
    g.walk(RIGHT)
    g.press(RIGHT, 12, 390)
    assert g.location() == TOWER and g.position() == (18, 10)
    shot(g, "escada")
    terrain(g)
    g.locate(TOWER, (15, 5))
    before = shot(g, "antes")
    assert ("1" in before["actors"]) == bool(upgrade_to)
    if upgrade_to:
        upgrade(g, upgrade_to)
    else:
        reload(g, "continue")
    assert "1" not in g.actors() and not g.var(0x415D)
    g.walk(RIGHT)
    shot(g, "passagem")
    assert g.position() == (16, 5) and g.unlocked() and "1" not in g.actors()
    g.heal()
    if side == "sul":
        challenge(g, side, True)
        g.heal()
    challenge(g, side)
    reload(g, "vitoria-continue")
    g.locate(TOWER, (17, 10))
    g.walk(RIGHT)
    g.press(RIGHT, 12, 320)
    assert g.location() == (35, 88) and g.position() == (18, 9)
    shot(g, "descida")
    g.locate((35, 88), (11, 17))
    g.walk(DOWN)
    g.press(DOWN, 12, 320)
    assert g.location() == LAVENDER and g.position() == (18, 7)
    shot(g, "rua")
    g.locate(TOWER, (18, 5))
    g.walk(LEFT)
    shot(g, "revisita")
    assert g.unlocked() and g.position() == (17, 5) and g.var(0x415D) == 1 and "1" not in g.actors()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("bridge", "previous", "roms", "out"):
        cli.add_argument(name, type=Path)
    cli.add_argument("ed", choices=("Normal", "Hard"))
    cli.add_argument("--only")
    args = cli.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    ed = args.ed
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, rom = args.previous / name, args.roms / name
    for group, run in [
        ("torre-leste", lambda g: tower(g, "leste", rom)),
        ("torre-sul", lambda g: tower(g, "sul")),
    ] + [
        (prefix + route, lambda g, key=route, dest=dest: island(g, key, dest))
        for route in PATHS
        for prefix, dest in [("legado-", rom), ("atual-", None)]
    ]:
        if args.only and args.only not in group:
            continue
        cart = old if group.startswith("legado") or group == "torre-leste" else rom
        execute(core, cart, args.out / ed / group, ed, "A/vinte/insignia-20", run)
