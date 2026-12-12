"""Compara as portarias e joga uma primeira Liga por ordem, a partir do navio."""

from resgate import ROOT, Rescue, execute
from seguir import LEFT, RIGHT, UP, A

# isort: split
from jornada import ACTIVE, choose

HOENN = (16, 10)
KANTO = (47, 0)


def gates(g, cleared):
    assert g.badges() == 24 and g.flag(0x1050) == cleared
    for loc in [KANTO, HOENN] if g.meta["ordem"] == "A" else [HOENN, KANTO]:
        hoenn = loc == HOENN
        name = "hoenn" if hoenn else "kanto"
        x = 9 if hoenn else 4
        g.locate(loc, (x, 3))
        if not hoenn and cleared:
            assert g.actors()["4"] == [5, 3]
            g.press(RIGHT, 1, 18)
            g.press(A, wait=165)
            g.capture(name)
            g.chat()
        else:
            g.talk(name, 185)
        if not cleared:
            g.walk(UP)
            assert g.position() == (x, 3)
        if hoenn:
            assert g.flag(0x107) == cleared
        g.capture(name + "-porta")


def advance(g, hoenn, n, prefix):
    g.walk(UP)
    g.press(0, 800 if (n == 3 and not hoenn) else 300, 0)
    if hoenn:
        assert g.position() == (5, 12)
        g.capture(f"{prefix}corredor-{n}")
        g.path((UP, 9))
        g.walk(UP)
        g.press(0, 320, 0)
    g.capture(f"{prefix}sala-{n + 1}")
    assert g.location() == ((16, n) if hoenn else (35, 75 + n)) and g.unlocked()


def ice_beam(c):
    # Com Water Absorb, Cacnea pode consumir todo o PP de Surf.
    if c.read16(ACTIVE + 140) in (273, 274, 275, 331, 332):
        for slot in range(4):
            if c.read16(ACTIVE + 12 + 2 * slot) == 58 and c.read8(ACTIVE + 37 + slot):
                return slot
    return choose(c)


def league(g):
    assert g.var(0x40FE) == 7
    g.heal()
    gates(g, True)
    hoenn = g.meta["ordem"] == "A"
    if attempt(g, hoenn, ""):
        return
    assert hoenn and g.location() == HOENN
    g.checkpoint("derrota")
    g.locate(HOENN, (9, 3))
    if g.actors()["3"] == [9, 2]:
        g.talk("nova-permissao", 185)
    assert attempt(g, hoenn, "volta-")


def attempt(g, hoenn, prefix):
    g.step(UP)
    for n in range(4):
        advance(g, hoenn, n, prefix)
        if n == 0:
            g.checkpoint(prefix + "entrada-liga")
        x, y = g.actors()["1"]
        assert x == 6 and g.position()[0] == 6 and g.position()[1] > y
        g.path((UP, g.position()[1] - y - 1))
        g.press(UP, 1, 18)
        g.press(A, wait=115)
        trainer = (261 if hoenn else 1164) + n
        flag = (0x4FB + n) if hoenn else (0x11A9 if n == 0 else 0x1800 + n)
        label = prefix + "elite-" + str(n + 1)
        result = g.fight(label, move_selector=ice_beam if prefix else choose)
        assert result["treinador"] == trainer
        if result["resultado"] == 2:
            return False
        assert g.flag(flag)
        g.checkpoint(label)
        if n < 3:
            g.path((LEFT, 1), (UP, 3), (RIGHT, 1))
    return True


if __name__ == "__main__":
    execute(league, ROOT / "galactic", "liberdade.sav", Rescue)
