"""Retoma as baterias da IA 2 nas ROMs de distribuição dos PRs #226 e #228."""

import json
import sys
from functools import partial

from aurora import stock, talk
from criacao import KEYS, supply, throw
from duas_ligas import MOD, ROOT, Regional, execute, validate
from lorelei import duel

# isort: split
from jornada import BATTLE, BATTLE_MENU, MAIN
from seguir import DOWN, LEFT, RIGHT, UP, A

sys.path.insert(0, str(MOD / "gen1-4-dewford-ivs"))
from test_services import Services

BUILD = json.loads((MOD / "gen1-4-rivais-golpes/manifest.json").read_bytes())
HARDEN = json.loads((MOD / "gen1-4-golpes-iniciais/rivais/manifest.json").read_bytes())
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
    menu = destinations(g)
    assert menu == [0, 6]
    g.checkpoint("lilycove")
    no_event(g)


def destinations(g):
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
    menu = menu[: menu.index(255)]
    g.steps[-1]["destinos"] = menu
    for _ in range(20):
        if g.unlocked():
            break
        g.press(2, wait=90)
    assert g.unlocked() and g.location() == PORT
    return menu


# Percursos dos testes de bilhetes e Lavender da IA 5.
SOUTH = "URRUUUUURRRRURRRRRUUUUUUULLLLLDLLLULUU"
FAR = "URRUUUUUUUURUUURUUUUUULLDDDLDDDLDDDLLUUUULUUUUUUULUUURRRRRURUUULLLLLLUUUURRRRRRDRDRRRRRRUU"
FOREST = "UUUUUUURRRRRRLLDRLL"


def route(g, keys, reverse=False):
    if reverse:
        keys = keys[::-1].translate(str.maketrans("UDLR", "DURL"))
    for key in keys:
        g.step(KEYS[key])


def catch(g, species, flag, direction):
    c = g.c
    assert not g.flag(flag)
    g.press(direction, 2, 22)
    g.press(A, wait=140)
    g.capture(f"encontro-{species}")
    for _ in range(110):
        if c.read32(MAIN) == BATTLE and c.read32(0x030024FC) == BATTLE_MENU:
            break
        g.press(A, wait=42)
    else:
        raise AssertionError(("encontro", species))
    throw(g, species, flag, 0)


def boat(g, name, destination, point, face=UP):
    talk(g, name, face=face)
    g.press(0, 220, 0)
    g.capture(name + "-chegada")
    assert g.location() == destination and g.position() == point and g.unlocked()


def voyage(g):
    no_event(g)
    svc = Services(g)
    # Somente a distribuição externa é preparada. O atendente faz a entrega.
    g.steps.append({"preparar": "distribuicao-eon", "entrada": len(g.inputs)})
    svc.native(0x0811E534, PENDING, 1)
    assert g.var(PENDING) == 1 and not g.flag(EON) and stock(g) == [(727, 1)]
    oldale(g, pending=True)
    assert g.var(PENDING) == 0 and g.flag(EON) and stock(g) == [(727, 1), (728, 1)]
    g.checkpoint("eon")
    harbor(g)
    boat(g, "southern", (26, 9), (13, 22))
    assert g.flag(SHOWN_EON) and not g.flag(SHOWN_MAP)
    supply(g, 1)
    route(g, SOUTH)
    assert g.position() == (15, 6)
    g.press(UP, 12, 225)
    assert g.location() == (26, 10)
    route(g, "UUUUULU")
    assert g.position() == (13, 12)
    dex = 380 if g.meta["ordem"] == "B" else 381
    catch(g, dex, 0x1C9, UP)
    g.checkpoint("lati")
    assert g.flag(0x1C9)
    route(g, "UUUUULU", reverse=True)
    g.press(DOWN, 12, 225)
    g.capture("volta-sul")
    assert g.location() == (26, 9)
    route(g, SOUTH, reverse=True)
    boat(g, "retorno-sul", PORT, (8, 11), DOWN)
    g.checkpoint("porto")
    assert not g.flag(MAP) and not g.flag(SHOWN_MAP)
    # Não há entrega do arco da marinheira nestas partidas.
    g.steps.append({"preparar": "old-sea-map-e-autorizacao", "entrada": len(g.inputs)})
    assert svc.native(0x0816869C, 731, 1)
    svc.native(0x0811E630, MAP)
    assert stock(g) == [(727, 1), (728, 1), (731, 1)] and g.flag(MAP)
    g.checkpoint("mapa")
    boat(g, "faraway", (26, 56), (13, 38))
    assert g.flag(SHOWN_MAP)
    supply(g, 1)
    route(g, FAR[:-1])
    g.press(UP, 12, 225)
    assert g.location() == (26, 57)
    route(g, FOREST)
    g.capture("esconderijo")
    catch(g, 151, 0x1CA, DOWN)
    g.checkpoint("mew")
    assert g.flag(0x1CA) and g.flag(0x1C9)
    route(g, FOREST, reverse=True)
    g.press(DOWN, 12, 225)
    assert g.location() == (26, 56)
    route(g, FAR[:-1], reverse=True)
    boat(g, "retorno-faraway", PORT, (8, 11), DOWN)
    g.checkpoint("retorno")
    assert g.flag(SHOWN_MAP) and g.flag(SHOWN_EON)
    assert destinations(g) == [0, 2, 5, 6]
    g.capture("cancelar")
    assert stock(g) == [(727, 1), (728, 1), (731, 1)]


CASES = {
    "viagem": (voyage, None, "lilycove.sav"),
    "lorelei": (partial(duel, mode="corrigida"), "lorelei-publica", "entrada.sav"),
    "balcao": (check_port, "criacao", "criacao.sav"),
}


def scenario():
    version = 226
    if "--harden" in sys.argv:
        sys.argv.remove("--harden")
        version = 228
    case = sys.argv.pop(1)
    return case, version


def settings(case, version):
    action, folder, seed = CASES[case]
    if case == "viagem":
        folder = f"ilhas-{version}/balcao"
    return action, ROOT / folder, seed, HARDEN if version == 228 else BUILD


if __name__ == "__main__":
    action, folder, seed, build = settings(*scenario())
    execute(action, folder, seed, Islands, build=build, validate=validate)
