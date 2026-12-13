"""Joga o capítulo de Porygon antes ou depois do quarteto da Creation Cave."""

from duas_ligas import BUILD, ROOT, Regional, execute, validate

# isort: split
from jornada import BAG, BATTLE, BATTLE_MENU, MAIN
from seguir import DOWN, LEFT, RIGHT, UP, A, CounterTest

CENTER = (15, 2)
HALL = (83, 11)
# Espécie, flag, aproximação da porta, caminho da câmara e direção do encontro.
ROOMS = [
    (483, 0x1B02, "L1 U12 L8", "R4 D7 L1 D1 L1 D14 R4 U1 R1", DOWN),
    (484, 0x1B18, "R12 D13 R1", "L2 U13 L15", UP),
    (487, 0x1AFA, "U11", "L2 D13 L12 D1", DOWN),
    (493, 0x1B32, "L5 D5 L1 D2 L1", "U14 R3 U1 R1", RIGHT),
]
KEYS = {"U": UP, "L": LEFT, "D": DOWN, "R": RIGHT}
BACK = {UP: DOWN, DOWN: UP, RIGHT: LEFT, LEFT: RIGHT}


def walk(g, route, reverse=False):
    buttons = [KEYS[s[0]] for s in route.split() for _ in range(int(s[1:]))]
    if reverse:
        buttons = [BACK[key] for key in reversed(buttons)]
    for button in buttons[:-1]:
        g.step(button)
    if reverse:
        g.press(buttons[-1], 12, 220)
    else:
        g.step(buttons[-1])


def event(g, name, stage, *, cancel=False):
    g.press(UP, 2, 16)
    g.press(A, wait=150)
    g.capture(name)
    for _ in range(70):
        if g.unlocked():
            break
        g.press(2 if cancel else A, wait=52)
    assert g.var(0x4083) == stage and g.unlocked(), (name, g.position(), g.var(0x4083))
    g.capture(name + "-fim")


def chapter(g):
    g.locate(CENTER, (9, 4))
    event(g, "adiar", 0, cancel=True)
    g.checkpoint("recusa")
    event(g, "aceitar", 1)
    g.locate(HALL, (13, 17))
    assert "1" in g.actors()
    event(g, "inicio", 2)
    g.path((LEFT, 7), (UP, 4))
    event(g, "lembranca", 3)
    g.checkpoint("memorias")
    g.path((RIGHT, 9), (UP, 6))
    event(g, "pergunta", 4)
    g.path((DOWN, 2), (LEFT, 5))
    event(g, "audiencia", 5)
    assert g.location() == CENTER and g.position() == (8, 5)
    g.press(0, 160, 0)
    assert {"5", "7"} <= g.actors().keys()
    g.path((LEFT, 4), (UP, 1))
    event(g, "erro", 5)
    g.step(RIGHT)
    event(g, "meio", 6)
    g.checkpoint("teclado")
    g.step(LEFT)
    event(g, "esquerda", 7)
    g.path((RIGHT, 2))
    event(g, "direita", 8)
    g.checkpoint("oracao")
    assert {"5", "6"} <= g.actors().keys() and "7" not in g.actors()


def balls(g):
    return [(i, n) for i, n in CounterTest(g).slots(1) if i]


def capture(g, species, flag, face, left):
    c = g.c
    assert not g.flag(flag) and "1" in g.actors()
    g.press(face, 1, 18)
    g.press(A, wait=178)
    g.capture(f"encontro-{species}")
    for _ in range(100):
        if c.read32(MAIN) == BATTLE and c.read32(0x030024FC) == BATTLE_MENU:
            break
        g.press(A, wait=52)
    else:
        raise AssertionError(species)
    throw(g, species, flag, left)
    g.checkpoint(str(species))
    assert "1" not in g.actors() and g.flag(flag)


def throw(g, species, flag, left):
    c = g.c
    assert c.read16(0x02000460) == species
    g.capture(f"batalha-{species}")
    g.steps[-1]["especie"] = c.read16(0x02000460)
    g.press(RIGHT, wait=15)
    g.press(A, wait=200)
    assert c.read32(MAIN) == 0x08169C4D
    for _ in range(6):
        if c.read8(BAG + 5) == 1:
            break
        g.press(RIGHT, wait=150)
    assert c.read8(BAG + 5) == 1 and balls(g)[2] == (4, left + 1)
    pos = c.read16(BAG + 10) + c.read16(BAG + 20)
    for _ in range(abs(2 - pos)):
        g.press(DOWN if pos < 2 else UP, wait=30)
    g.press(A, wait=110)
    assert c.read16(0x02006BC4) == 4
    g.capture(f"bola-{species}")
    g.press(A, wait=760)
    g.capture(f"captura-{species}")
    for _ in range(3):
        g.press(A, wait=210)
    for _ in range(10):
        if g.unlocked():
            break
        g.press(2, wait=160)
    for _ in range(12):
        if g.unlocked():
            break
        g.press(A, wait=200)
        g.press(2, wait=120)
    assert g.unlocked() and c.read8(0x02000148) == 7 and g.flag(flag)
    assert balls(g) == [(1, 4), (2, 2)] + ([(4, left)] if left else [])


def supply(g, amount):
    # Atalho de teste em cópia do save. Conservar as Poké Balls e Great Balls.
    assert balls(g) == [(1, 4), (2, 2)]
    c = g.c
    empty = c.read32(0x030052CC) + 0x1098
    assert c.read16(empty) == 0
    c.write16(empty, 4)
    c.write16(empty + 2, c.read16(c.read32(0x030052D0) + 0xB4) ^ amount)
    g.steps.append({"master_balls_adicionadas": amount, "entrada": len(g.inputs)})


def quartet(g):
    supply(g, 4)
    g.locate(HALL, (13, 17))
    for i, (species, flag, approach, path, face) in enumerate(ROOMS):
        walk(g, approach)
        g.capture(f"porta-{species}")
        g.press(UP, 12, 220)
        assert g.location() == (97, 27 + i)
        walk(g, path)
        capture(g, species, flag, face, 3 - i)
        walk(g, path, reverse=True)
        if species in (483, 493):
            g.press(DOWN, 12, 220)
        elif species == 487:
            g.press(UP, 12, 220)
        g.capture(f"volta-{species}")
        assert g.location() == HALL and g.unlocked(), (g.location(), g.position())


def play(g):
    assert g.var(0x4083) == 0 and not any(g.flag(f) for _, f, *_ in ROOMS)
    if g.meta["ordem"] == "A":
        chapter(g)
        quartet(g)
    else:
        quartet(g)
        chapter(g)
    g.locate(HALL, (11, 9))
    assert "6" in g.actors()
    event(g, "epilogo", 8)
    g.checkpoint("criacao")
    assert all(g.flag(f) for _, f, *_ in ROOMS)


if __name__ == "__main__":
    execute(play, ROOT / "segundo-hall", "dois-titulos.sav", Regional, build=BUILD, validate=validate)
