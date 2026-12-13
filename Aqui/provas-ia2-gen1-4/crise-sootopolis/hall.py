"""Vence o campeão e reinicia a partir do registro automático do Hall da Fama."""

import os

from ligas import ROOT, Rescue, execute, ice_beam

# isort: split
from jornada import ACTIVE, BAG, PARTY
from seguir import DOWN, FIELD, LEFT, MAIN, RIGHT, UP, A, CounterTest, digest

SEEDS = {"A": "volta-elite-4.sav", "B": "elite-4.sav"}


class Champion(Rescue):
    after_duel = False

    def unlocked(self):
        # A cerimônia prossegue automaticamente quando o combate termina.
        if self.after_duel:
            return self.c.read32(MAIN) == FIELD
        return super().unlocked()

    def capture(self, name):
        if name == "campeao-fim":
            self.press(0, 120, 0)
        super().capture(name)
        if name == "campeao-luta":
            self.after_duel = True

    def automatic(self):
        tag = "hall"
        save = self.output / (tag + ".sav")
        state = self.state()
        stored = {
            "map_id": tag,
            "arquivo": save.name,
            "grupo_numero": list(self.location()),
            "depois_continue": list(self.position()),
            "progresso": self.progress(),
        }
        for _ in range(80):
            self.press(A, wait=72)
        assert self.c.export_save(os.fsencode(save))
        stored["save_sha256"] = digest(save.read_bytes())
        self.c.stop()
        self.boot(save)
        print("Continue", self.location(), self.position(), self.flag(self.victory), flush=True)
        assert self.flag(self.victory) and self.state() == state
        self.steps.append(
            {"save": stored, "entrada": len(self.inputs), "estado": state, "automatico": True}
        )
        self.capture("hall-continue")


def choose(c):
    enemy = c.read16(ACTIVE + 140)
    moves = {c.read16(ACTIVE + 12 + i * 2): i for i in range(4) if c.read8(ACTIVE + 37 + i)}
    # Guardar o gelo para Exeggcute e os Pokémon de planta da equipe de Wallace.
    order = (58, 57, 249) if enemy in (72, 102, 270, 271, 272) else (249, 57, 58)
    return next((moves[m] for m in order if m in moves), ice_beam(c))


def recover(g):
    menu = CounterTest(g)
    while g.c.read16(PARTY + 86) < g.c.read16(PARTY + 88) and menu.quantity(28):
        hp = g.c.read16(PARTY + 86)
        prev = menu.quantity(28)
        menu.open_bag()
        for _ in range(5):
            if g.c.read8(BAG + 5) == 0:
                break
            menu.key(RIGHT)
        target = next(i for i, (item, n) in enumerate(menu.slots(0)) if item == 28 and n)
        current = g.c.read16(BAG + 8) + g.c.read16(BAG + 18)
        menu.key(DOWN if target >= current else UP, abs(target - current))
        menu.key(A)
        assert g.c.read16(0x02006BC4) == 28
        g.capture(f"pocao-{prev}")
        menu.key(A, 2)
        menu.close()
        assert menu.quantity(28) == prev - 1 and g.c.read16(PARTY + 86) > hp
        g.steps[-1].update(pocoes=[prev, prev - 1], ps=[hp, g.c.read16(PARTY + 86)])


def hall(g, *, hoenn=None):
    if hoenn is None:
        hoenn = g.meta["ordem"] == "A"
    g.victory = 0xB5A if hoenn else 0x1AC2
    assert not g.flag(g.victory)
    recover(g)
    g.path((LEFT, 1), (UP, 3), (RIGHT, 1))
    if hoenn:
        g.walk(UP)
        g.press(0, 200, 0)
        assert g.location() == (16, 8) and g.position() == (5, 33)
        g.capture("corredor")
        g.path((UP, 30))
    g.walk(UP)
    g.press(0, 360, 0)
    g.capture("desafio")
    assert g.location() == ((16, 4) if hoenn else (35, 79))
    result = g.fight("campeao", move_selector=choose)
    g.after_duel = False
    assert result["resultado"] == 1
    assert result["treinador"] in ([335] if hoenn else [1192, 1193, 1194])
    target = (16, 11) if hoenn else (35, 80)
    for _ in range(150):
        if g.location() == target:
            break
        g.press(A, wait=64)
    assert g.location() == target
    g.press(0, 200, 0)
    g.capture("cerimonia")
    for _ in range(80):
        if g.flag(g.victory):
            break
        g.press(A, wait=60)
    assert g.flag(g.victory)
    g.automatic()


if __name__ == "__main__":
    execute(hall, ROOT / "ligas", SEEDS, Champion)
