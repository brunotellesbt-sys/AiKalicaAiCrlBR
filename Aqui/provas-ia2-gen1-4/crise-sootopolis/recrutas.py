"""Confere a exigência dos 18 recrutas entre o convés e a prisão."""

from seletiva import HALL, ROOT, SHIP, Rescue, execute, stage

# isort: split
from seguir import LEFT, RIGHT, UP

# Posição de abordagem do jogador, na ordem dos treinadores 1570 a 1587.
SITES = [
    (63, 2, 4, RIGHT),
    (55, 16, 7, RIGHT),
    (55, 4, 10, RIGHT),
    (57, 1, 8, RIGHT),
    (57, 8, 6, RIGHT),
    (62, 7, 14, UP),
    (62, 5, 13, RIGHT),
    (62, 4, 2, LEFT),
    (62, 6, 2, RIGHT),
    (59, 2, 4, RIGHT),
    (56, 11, 5, RIGHT),
    (56, 11, 11, LEFT),
    (56, 11, 16, LEFT),
    (58, 24, 6, RIGHT),
    (21, 7, 30, RIGHT),
    (21, 23, 30, LEFT),
    (21, 7, 22, RIGHT),
    (21, 23, 22, LEFT),
]


def count(g, n):
    stage(g, 8)
    assert g.flag(0x500 + 1588) and g.flag(0x1050)
    assert [i for i in range(18) if g.flag(0x500 + 1570 + i)] == list(range(n))


def block(g, n):
    g.face(HALL, (15, 11))
    g.press(0, 90, 0)
    g.capture(f"faltam-{18 - n}")
    g.chat()
    count(g, n)


def enter(g):
    g.face(SHIP, (36, 3), RIGHT)
    g.chat()
    assert g.location() == HALL and g.position() == (15, 34)


def recruits(g):
    block(g, 0)
    for i, (num, x, y, key) in enumerate(SITES):
        if i % 3 == 0:
            g.heal()
        if i == 14:
            enter(g)
            g.capture("reentrada")
        if i == 17:
            block(g, 17)
        where = HALL if num == 21 else (24, num)
        g.challenge(where, (x, y), key)
        trainer = 1570 + i
        label = f"recruta-{trainer}"
        result = g.fight(label)
        assert result["resultado"] == 1 and result["treinador"] == trainer
        count(g, i + 1)
        if i in [4, 8, 13, 16, 17]:
            g.checkpoint(label)
            count(g, i + 1)


if __name__ == "__main__":
    execute(recruits, ROOT / "seletiva", "prisao.sav", Rescue)
