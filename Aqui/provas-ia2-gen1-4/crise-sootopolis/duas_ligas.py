"""Retoma a v12 em casa, acompanha a TV e joga a Elite da outra região."""

import json

from ligas import HOENN, KANTO, ROOT, Rescue, attempt, execute
from retorno import validate as verify_save

# isort: split
from seguir import DOWN, LEFT, MOD, RIGHT, UP, A, CounterTest

BUILD = json.loads((MOD / "gen1-4-regiao-continue/manifest.json").read_bytes())
HOENN_TITLE = 0xB5A
KANTO_TITLE = 0x1AC2


class Regional(Rescue):
    def capture(self, name):
        super().capture(name)
        self.steps[-1].update(secao=self.c.read8(0x02001AA0 + 20), kanto=self.c.read8(0x030067D1))


def validate(raw, step, last):
    return verify_save(raw, step, last, previous_version=12)


def ticket(g, received):
    assert g.flag(0x123) == g.flag(0xFF) == received
    assert [(i, n) for i, n in CounterTest(g).slots(4) if i == 727] == ([(727, 1)] if received else [])
    if received:
        assert g.var(0x40D5) == int(g.meta["ordem"] == "B")


def mother(g, second=False):
    blue = g.meta["ordem"] == "B"
    event = second == blue
    assert g.location() == (1, 1) and g.position() == (6, 6)
    assert g.flag(HOENN_TITLE) == (second or not blue)
    assert g.flag(KANTO_TITLE) == (second or blue)
    ticket(g, second and not blue)
    g.path((RIGHT, 1), (UP, 4))
    g.walk(UP)
    g.press(0, 250, 0)
    assert g.location() == (1, 0) and g.actors()["1"] == [2, 6]
    g.path((LEFT, 3), (DOWN, 2), (LEFT, 3))
    g.press(DOWN, 1, 18)
    g.press(A, wait=185)
    g.capture("mae")
    if event:
        for i in range(10):
            g.press(A, wait=114)
            if i in (0, 4, 9):
                g.capture({0: "bilhete", 4: "tv", 9: "cor"}[i])
        assert g.flag(0x123) and not g.flag(0xFF)
        if blue:
            g.press(DOWN, wait=42)
            g.capture("azul")
        g.press(A, wait=114)
        g.capture("escolha")
    g.chat()
    ticket(g, second or not blue)
    g.checkpoint("familia")
    g.press(DOWN, 1, 18)
    g.press(A, wait=150)
    g.capture("revisita")
    g.chat()
    ticket(g, second or not blue)
    g.path((RIGHT, 6), (DOWN, 3))
    g.walk(DOWN)
    g.press(0, 220, 0)
    g.capture("saida")
    assert g.location() == (0, 9) and g.position() == (5, 9)
    if event:
        assert not g.unlocked() and g.actors()["8"] == [5, 10]
        g.chat()
        assert g.location() == (1, 4) and g.position() == (6, 5)
        g.capture("birch")
    else:
        assert g.unlocked() and "8" not in g.actors()
    ticket(g, second or not blue)


def play(g):
    mother(g)
    g.heal()
    hoenn = g.meta["ordem"] == "B"
    if hoenn:
        g.locate(HOENN, (9, 3))
        assert g.actors()["3"] == [8, 2] and g.actors()["4"] == [11, 2]
    else:
        g.locate(KANTO, (4, 3))
        assert g.actors()["4"] == [5, 3]
    g.capture("portaria")
    assert attempt(g, hoenn, "segunda-")


if __name__ == "__main__":
    execute(play, ROOT / "retorno", "pos-jogo.sav", Regional, build=BUILD, validate=validate)
