"""Continua os saves de Rayquaza com a escolta e o último ginásio."""

from pathlib import Path

from crise import Journey, execute
from seguir import DOWN, LEFT, RIGHT, UP, A

ROOT = Path(__file__).resolve().parent
BEACH = (99, 0)
PORT = (76, 40)


class Rescue(Journey):
    def actors(self):
        return {
            str(self.c.read8(j + 8)): [self.c.read16(j + 16) - 7, self.c.read16(j + 18) - 7]
            for j in range(0x02001590, 0x02001590 + 36 * 16, 36)
            if self.c.read8(j) & 1
        }

    def surfing(self):
        return bool(self.c.read8(0x02001560) & 8)

    def capture(self, name):
        super().capture(name)
        self.steps[-1].update(
            atores=self.actors(), surf=self.surfing(), resgate=self.var(0x40E5), titas=self.var(0x409B)
        )

    def step(self, key):
        old = self.position()
        for _ in range(4):
            self.press(key, 3, 25)
            if self.position() != old:
                break
        if not self.unlocked():
            # Uma chamada do PokéNav ou a animação de desembarque pode interromper o Surf.
            self.press(0, 160, 0)
            self.capture("pausa-" + str(len(self.inputs)))
            self.chat()
        x, y = old
        dx, dy = {UP: (0, -1), DOWN: (0, 1), LEFT: (-1, 0), RIGHT: (1, 0)}[key]
        assert self.position() == (x + dx, y + dy), (old, key, self.position())

    def path(self, *segments):
        for key, n in segments:
            for _ in range(n):
                self.step(key)

    def talk(self, name, wait=150):
        self.press(UP, 1, 18)
        self.press(A, wait=wait)
        self.capture(name)
        self.chat()

    def save_at(self, tag, stage, loc, point, sea=False):
        for i in range(2):
            assert self.var(0x40E5) == stage and self.location() == loc and self.position() == point
            assert self.surfing() == sea
            if not i:
                self.checkpoint(tag)


def signal(g):
    g.press(UP, 1, 18)
    g.press(A, wait=170)
    g.capture("sinal")
    g.press(2, wait=140)
    g.chat()
    g.save_at("adiar", 2, BEACH, (6, 19))
    assert g.actors().get("8") == [3, 20] and "6" not in g.actors()
    g.press(UP, 1, 18)
    g.press(A, wait=170)
    g.capture("aceitar")
    expected = [
        ("lugia", {"6": [11, 20], "8": [3, 22]}),
        ("articuno", {"9": [9, 16], "8": [3, 20]}),
        ("zapdos", {"10": [11, 16], "8": [3, 17]}),
        ("moltres", {"11": [10, 17], "4": [7, 17], "5": [8, 17]}),
        ("kyogre", {"7": [12, 16]}),
    ]
    for _ in range(180):
        g.press(A, wait=44)
        if g.location() == BEACH and expected:
            label, points = expected[0]
            actors = g.actors()
            if points.items() <= actors.items():
                assert label == "kyogre" or "6" in actors
                g.capture(label)
                expected.pop(0)
        if g.location() == PORT and g.var(0x40E5) == 3 and not expected:
            g.press(0, 145, 0)
            assert g.var(0x40E5) == 3
            g.capture("chegada-porto")
            g.chat()
            break
    assert not expected and g.var(0x40E5) == 4, expected
    g.save_at("porto", 4, PORT, (8, 12))


def resgate(g):
    assert g.var(0x40E5) == 0 and g.var(0x40CA) == 3 and g.badges() == 23
    g.locate((0, 7), (23, 45))
    g.walk(UP)
    assert g.location() == PORT
    g.capture("entrada-porto")
    for key in (UP, LEFT, LEFT, LEFT, UP):
        g.walk(key)
    assert g.position() == (8, 12)
    g.talk("oferta", 125)
    g.save_at("desembarque", 1, BEACH, (7, 19))
    g.walk(LEFT)
    g.talk("interromper", 170)
    g.save_at("ausencia", 1, PORT, (8, 12))
    g.talk("retomar", 125)
    assert g.location() == BEACH and g.position() == (7, 19) and g.var(0x40E5) == 1
    g.walk(RIGHT)
    g.talk("luffy")
    for key in (RIGHT, UP, UP):
        g.walk(key)
    g.talk("surf", 120)
    g.press(0, 100, 0)
    assert g.position() == (9, 16) and g.surfing()
    g.path((UP, 2), (RIGHT, 3))
    assert g.actors().get("3") == [12, 13] and g.position() == (12, 14)
    g.talk("manaphy")
    g.path((RIGHT, 5), (UP, 6))
    assert not g.surfing() and g.position() == (17, 8)
    g.talk("naufragos", 125)
    g.save_at("salvos", 2, BEACH, (17, 8))
    g.step(DOWN)
    g.press(DOWN, 1, 18)
    g.press(A, wait=120)
    g.chat()
    g.press(0, 100, 0)
    g.path((DOWN, 4), (LEFT, 6))
    g.save_at("escolta", 2, BEACH, (11, 14), True)
    assert not {"4", "5"} & g.actors().keys()
    g.path((LEFT, 4), (DOWN, 5), (LEFT, 1))
    signal(g)
    g.leader(6, (23, 8))
    assert g.state()["insignias"] == [255, 255, 255] and g.var(0x40E5) == 4


if __name__ == "__main__":
    execute(resgate, ROOT, "rayquaza.sav", Rescue)
