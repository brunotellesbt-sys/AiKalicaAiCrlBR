"""Segue as pistas do navio e salva durante o capítulo de Eren."""

from resgate import ROOT, Rescue, execute
from seguir import DOWN, LEFT, RIGHT, UP, A

ROAD = (24, 43)
WISH = (98, 31)
TITANS = (83, 3)
SHIP = (24, 66)


def stage(g, value):
    assert g.var(0x409B) == value and g.var(0x40E5) == 4
    assert g.badges() == 24 and g.var(0x40FE) == 0


def resume(g, name, value):
    stage(g, value)
    g.checkpoint(name)
    stage(g, value)


def ship(g, name, value):
    g.face(SHIP, (36, 3), RIGHT)
    assert not g.unlocked()
    g.press(0, 65, 0)
    g.capture(name)
    g.chat()
    assert g.location() == SHIP and g.position() == (36, 3)
    stage(g, value)


def wish(g):
    g.locate(ROAD, (38, 4))
    g.capture("victory-road")
    g.walk(UP)
    assert g.location() == WISH and g.position() == (20, 23)
    g.capture("camara")
    g.path((LEFT, 3), (UP, 2))
    assert g.actors()["2"] == [17, 20]
    g.press(UP, 1, 18)
    g.press(A, wait=150)
    g.capture("eren")
    for _ in range(60):
        g.press(A, wait=50)
        if "3" in g.actors():
            g.press(0, 140, 0)
            g.capture("jirachi")
            break
    assert "3" in g.actors()
    g.chat()
    resume(g, "estrela", 1)
    assert not {"2", "3"} & g.actors().keys()
    g.path((DOWN, 2), (RIGHT, 2))
    g.walk(RIGHT)
    assert g.location() == ROAD and g.position() == (38, 3)
    g.walk(DOWN)
    g.capture("volta")


def titas(g):
    stage(g, 0)
    ship(g, "pista-estrela", 0)
    wish(g)
    ship(g, "pista-titas", 1)
    g.locate((90, 68), (20, 20))
    g.walk(UP)
    assert g.location() == TITANS and g.position() == (14, 19)
    g.capture("entrada")
    g.path((LEFT, 2), (UP, 2), (RIGHT, 2))
    g.talk("ordem")
    g.path((RIGHT, 1), (UP, 1))
    g.talk("rose-antes")
    stage(g, 1)
    g.path((DOWN, 1), (LEFT, 8), (UP, 10), (LEFT, 1))
    g.press(UP, 1, 18)
    g.press(A, wait=160)
    g.press(A, wait=135)
    g.capture("adiar-maria")
    g.press(2, wait=140)
    g.chat()
    resume(g, "recusa", 1)
    g.talk("regirock")
    resume(g, "maria", 2)
    g.path((RIGHT, 1), (DOWN, 1), (RIGHT, 5), (DOWN, 9), (RIGHT, 3), (UP, 1))
    g.talk("regice")
    resume(g, "rose", 3)
    g.path((DOWN, 1), (LEFT, 2), (UP, 10), (RIGHT, 2))
    g.talk("registeel")
    resume(g, "sina", 4)
    g.path((DOWN, 1), (LEFT, 5))
    assert not {"5", "6", "8"} & g.actors().keys()
    g.talk("regigigas")
    resume(g, "fundador", 7)
    assert g.actors()["8"] == [8, 9]
    g.path((LEFT, 1), (DOWN, 2), (LEFT, 1))
    g.talk("groudon", 300)
    resume(g, "titas", 8)
    assert not set("12345678") & g.actors().keys()
    g.path((DOWN, 3), (RIGHT, 4), (DOWN, 6), (RIGHT, 1))
    g.walk(RIGHT)
    g.press(0, 170, 0)
    g.capture("saida")
    assert g.location() == (90, 68)
    ship(g, "pista-seletiva", 8)
    resume(g, "navio", 8)


if __name__ == "__main__":
    execute(titas, ROOT / "resgate", "insignia-24.sav", Rescue)
