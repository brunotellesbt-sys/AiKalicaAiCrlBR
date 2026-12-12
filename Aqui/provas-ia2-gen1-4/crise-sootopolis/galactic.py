"""Joga as duas duplas, Cyrus e Giratina. Confere a volta às celas após reiniciar."""

from recrutas import ROOT, SHIP, count, enter, execute

# isort: split
from seguir import DOWN, LEFT, RIGHT, UP, CounterTest
from seletiva import Qualifier


class Finale(Qualifier):
    stages = None

    def prizes(self):
        bag = CounterTest(self)
        return [bag.quantity(i) for i in [792, 794, 793]]

    def capture(self, name):
        super().capture(name)
        self.steps[-1].update(galactic=self.var(0x40FE), premios=self.prizes())

    def start_round(self, entry):
        state = self.var(0x40FE)
        entry["etapa"] = state
        # Na luta selvagem ainda consta o ID de Cyrus no campo do treinador.
        if state == 3:
            entry["ultimo_treinador"] = entry["treinador"]
            entry["treinador"] = None
        if state in [0, 1]:
            entry["segundo"] = self.c.read8(0x02000829) | self.c.read8(0x0200082A) << 8
            entry["parceiro"] = self.c.read16(0x02000846)
        print(
            "Etapa",
            state,
            entry["treinador"],
            [(p["especie"], p["nivel"]) for p in entry["adversarios"]],
            flush=True,
        )
        self.capture(["eren", "luffy", "cyrus", "giratina"][state])

    def press(self, *args, **kwargs):
        super().press(*args, **kwargs)
        if self.stages is not None:
            state = self.var(0x40FE)
            if state != self.stages[-1]:
                self.stages.append(state)
                print("Galactic", state, self.prizes(), flush=True)


def finale(g):
    count(g, 18)
    before = g.prizes()
    g.heal()
    enter(g)
    g.path((UP, 23))
    assert g.position() == (15, 11)
    g.capture("celas")
    g.press(UP, 1, 18)
    g.press(1, wait=145)
    g.capture("desafio")
    g.rounds = []
    g.stages = [0]
    report = g.fight("galactic")
    report.update(rodadas=g.rounds, etapas=g.stages)
    g.stages = g.rounds = None
    g.write()
    print("Fim", g.location(), g.position(), g.var(0x40FE), g.prizes(), flush=True)
    assert g.var(0x40FE) == 7 and g.prizes() == [i + 1 for i in before]
    g.checkpoint("galactic")
    assert g.var(0x40FE) == 7 and g.prizes() == [i + 1 for i in before]
    assert set(g.actors()) == {"255"}
    # A casa central de cada soleira tem colisão. Entrar pelas laterais.
    g.path((LEFT, 2), (UP, 6), (RIGHT, 2))
    g.capture("centro")
    g.path((LEFT, 2), (DOWN, 2), (LEFT, 5), (UP, 2), (LEFT, 2))
    g.capture("oeste")
    g.path(
        (RIGHT, 2), (DOWN, 2), (RIGHT, 5), (DOWN, 2), (RIGHT, 4), (UP, 2), (RIGHT, 5), (UP, 2), (RIGHT, 2)
    )
    g.capture("leste")
    g.path((LEFT, 2), (DOWN, 2), (LEFT, 5), (DOWN, 2), (LEFT, 2), (DOWN, 25))
    g.step(DOWN)
    g.capture("soleira")
    g.walk(DOWN)
    g.press(0, 180, 0)
    g.capture("retorno")
    assert g.location() == SHIP and g.position() == (36, 3) and g.var(0x40FE) == 7
    g.checkpoint("liberdade")


if __name__ == "__main__":
    execute(finale, ROOT / "recrutas", "recruta-1587.sav", Finale)
