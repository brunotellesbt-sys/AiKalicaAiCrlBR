"""Retoma as baterias da IA 2 nas ROMs de distribuição do #226."""

from functools import partial
import json
import sys

from aurora import stock, talk
from duas_ligas import MOD, ROOT, Regional, execute, validate
from lorelei import duel

# isort: split
from seguir import DOWN, LEFT, RIGHT, UP, A

sys.path.insert(0, str(MOD / "gen1-4-dewford-ivs"))
from test_services import Services

BUILD = json.loads((MOD / "gen1-4-rivais-golpes/manifest.json").read_bytes())
PENDING, EON, MAP = 0x403F, 0xBA9, 0xBCC
SHOWN_EON, SHOWN_MAP = 0x1AE, 0x1B0
PORT = (13, 10)


class Islands(Regional):
    def capture(self, name):
        super().capture(name)
        self.steps[-1].update(
            bilhetes=stock(self),
            pendente=self.var(PENDING),
            tv=self.var(0x40D5),
            autorizacoes=[self.flag(f) for f in (EON, MAP)],
            apresentados=[self.flag(f) for f in (SHOWN_EON, SHOWN_MAP)],
        )


def oldale(g, pending=False):
    g.locate((2, 2), (2, 6))
    g.press(LEFT, 12, 840)
    g.chat()
    assert g.location() == (2, 3) and g.position() in ((2, 6), (2, 4))
    if g.position() == (2, 6):
        g.path((UP, 2))
    g.step(LEFT)
    assert g.position() == (1, 4)
    g.capture("balcao")
    g.press(UP, 2, 22)
    g.press(A, wait=160)
    if pending:
        assert g.actors()["4"] == [1, 2] and g.c.read16(0x02001504) == 4
        g.capture("entrega")
        g.chat()
    else:
        assert "4" not in g.actors() and g.unlocked()
        g.capture("sem-entrega")


def harbor(g):
    g.locate((0, 5), (12, 33))
    g.press(UP, 12, 225)
    assert g.location() == PORT
    g.path((UP, 3), (LEFT, 3))
    assert g.position() == (8, 11)


def no_event(g):
    assert stock(g) == [(727, 1)] and g.var(PENDING) == 0
    assert not any(g.flag(f) for f in (EON, MAP, SHOWN_EON, SHOWN_MAP))
    assert g.var(0x40D5) == int(g.meta["ordem"] == "B") and g.var(0x4083) == 8


def check_port(g):
    no_event(g)
    oldale(g)
    no_event(g)
    g.checkpoint("oldale")
    assert "4" not in g.actors() and g.actors()["2"] == [2, 2]
    g.step(RIGHT)
    talk(g, "vizinha", cancel=True)
    no_event(g)
    harbor(g)
    g.press(UP, 2, 22)
    g.press(A, wait=160)
    g.capture("bilheteria")
    for _ in range(20):
        if Services(g).task(0x0820CBA1):
            break
        assert g.location() == PORT and not g.unlocked()
        g.press(A, wait=90)
    else:
        raise AssertionError("menu de Lilycove")
    g.press(0, 40, 0)
    menu = [g.c.read8(0x030018B8 + i) for i in range(7)]
    g.capture("destinos")
    assert menu[: menu.index(255)] == [0, 6]
    g.steps[-1]["destinos"] = menu[: menu.index(255)]
    for _ in range(20):
        if g.unlocked():
            break
        g.press(2, wait=90)
    assert g.unlocked() and g.location() == PORT
    g.checkpoint("lilycove")
    no_event(g)


CASES = {
    "lorelei": (partial(duel, mode="corrigida"), "lorelei-publica", "entrada.sav"),
    "balcao": (check_port, "criacao", "criacao.sav"),
}

if __name__ == "__main__":
    action, folder, seed = CASES[sys.argv.pop(1)]
    execute(action, ROOT / folder, seed, Islands, build=BUILD, validate=validate)
