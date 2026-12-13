"""Repete a viagem de Deoxys nas cópias com dois títulos."""

from criacao import BUILD, KEYS, ROOT, Regional, execute, supply, throw, validate

# isort: split
from jornada import BATTLE, BATTLE_MENU, MAIN
from seguir import DOWN, LEFT, RIGHT, UP, A, CounterTest

TRIANGLE = [
    ("", "U"),
    ("LLLD", "L"),
    ("UUUUURRR", "U"),
    ("RRRRDDDD", "D"),
    ("UULLLLLL", "L"),
    ("RRRR", "R"),
    ("DDLL", "D"),
    ("DLLL", "L"),
    ("RRRRRR", "R"),
    ("LLL", "D"),
    ("UUU", "U"),
]

MOSSDEEP = "LLLDDDDDDDDDRRRRRRDDRDRDRRDRRRDRDDRRRDRDRRRRUUUUUURRRRRRUUUUUUUR"


def talk(g, label, cancel=False, face=UP):
    g.press(face, 2, 22)
    g.press(A, wait=165)
    g.capture(label)
    for i in range(55):
        if g.unlocked():
            return
        g.press(2 if cancel else A, wait=78)
    raise AssertionError(label)


def stock(g):
    return [(i, n) for i, n in CounterTest(g).slots(4) if 727 <= i <= 731]


def journey(g):
    assert stock(g) == [(727, 1)] and g.var(0x40FE) == 7 and not g.flag(0xBCB)
    g.locate((0, 6), (38, 10))
    for step in MOSSDEEP:
        g.step(KEYS[step])
    g.press(UP, 12, 225)
    assert g.location() == (14, 9)
    g.path((UP, 6), (LEFT, 5))
    talk(g, "recusar", True)
    assert stock(g) == [(727, 1)] and not g.flag(0xBCB)
    talk(g, "aceitar")
    assert stock(g) == [(727, 1), (730, 1)] and g.flag(0xBCB)
    g.checkpoint("aurora")
    talk(g, "repetir")
    assert stock(g) == [(727, 1), (730, 1)] and not g.flag(0x1AF)
    g.path((RIGHT, 5), (DOWN, 6))
    g.press(DOWN, 12, 225)
    assert g.location() == (0, 6)
    g.locate((0, 5), (12, 33))
    g.press(UP, 12, 225)
    assert g.location() == (13, 10)
    g.path((UP, 3), (LEFT, 3))
    talk(g, "embarque")
    g.press(0, 225, 0)
    g.capture("ilha")
    assert g.location() == (26, 59) and g.flag(0x1AF)
    supply(g, 1)
    g.step(UP)
    g.press(UP, 12, 225)
    assert g.location() == (26, 58)
    g.path((UP, 11))
    for i, (route, face) in enumerate(TRIANGLE):
        for step in route:
            g.step(KEYS[step])
        assert g.var(0x4035) == i and (i == 0 or g.var(0x4034) == len(route))
        g.press(KEYS[face], 2, 20)
        g.capture(f"triangulo-{i}")
        g.press(A, wait=120)
    c = g.c
    for _ in range(110):
        if c.read32(MAIN) == BATTLE and c.read32(0x030024FC) == BATTLE_MENU:
            break
        g.press(A, wait=56)
    assert c.read16(0x02000460) == 386 and c.read32(MAIN) == BATTLE
    throw(g, 386, 0x1AD, 0)
    g.checkpoint("deoxys")
    assert g.flag(0x1AD) and g.flag(0x1AF)
    g.path((DOWN, 13))
    g.press(DOWN, 12, 220)
    g.capture("cais")
    assert g.location() == (26, 59)
    g.step(DOWN)
    talk(g, "retorno", face=DOWN)
    g.press(0, 220, 0)
    assert g.location() == (13, 10) and g.position() == (8, 11)
    g.path((RIGHT, 3), (DOWN, 3))
    g.press(DOWN, 12, 220)
    assert g.location() == (0, 5) and g.position() == (12, 33)
    g.checkpoint("lilycove")
    assert stock(g) == [(727, 1), (730, 1)] and g.flag(0x1AD)


if __name__ == "__main__":
    execute(journey, ROOT / "segundo-hall", "dois-titulos.sav", Regional, build=BUILD, validate=validate)
