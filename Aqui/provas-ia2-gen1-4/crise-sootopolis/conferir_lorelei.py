"""Compara os dois lados da troca de adversário após reiniciar em Kanto."""

from functools import partial

from conferir_duas_ligas import ROOT, battle, chain, check, package, slots, story
from lorelei import scenario, validate


def verify(read, edition, order, *, setting):
    mode, folder, source, build = setting
    stages = [("entrada", [35, 75], [6, 7], 4, 8)] if mode == "publica" else []
    kanto = order == "B"
    rematch = not kanto if mode == "publica" else kanto

    def team(e, state):
        check(
            [p["especie"] for p in e["adversarios"]] == [86, 90, 220 if rematch else 79, 238, 131], "time"
        )
        return battle(e, state)

    screens = chain(
        read,
        edition,
        order,
        folder,
        source,
        stages,
        [1470 if rematch else 1164],
        team,
        build=build,
        validate=validate,
    )
    if stages:
        story(slots(read(order + "/entrada.sav"))[1][1], not kanto, kanto, False, kanto)
    for name, event in screens.items():
        if event["tela"]["grupo_numero"] == [35, 75]:
            original = mode == "publica" and name != "indigo-sala-1"
            check(event["secao"] == 137 and event["kanto"] == int(not original), name)
    check(
        screens["fala"]["tela"]["xy"] == [6, 6] and screens["fala"]["tela"]["grupo_numero"] == [35, 75],
        "fala",
    )


if __name__ == "__main__":
    setting = scenario()
    package(partial(verify, setting=setting), ROOT / ("lorelei-" + setting[0]), ["fala", "lorelei-luta"])
