"""Testa os quatro IDs adicionais de Kanto em cópias das partidas com dois títulos."""

from conferir_duas_ligas import chain, check, package, slots, story
from duas_ligas import BUILD, ROOT, Regional, execute, validate

POINTS = [(45, 11, 13), (5, 10, 22), (8, 15, 32), (9, 24, 31)]


def play(g):
    for sec, (n, x, y) in enumerate(POINTS, 209):
        g.locate((76, n), (x, y))
        g.capture(f"entrada-{sec}")
        g.checkpoint(f"secao-{sec}")
        assert g.c.read8(0x030067D1) == 1 and g.c.read8(0x02001AA0 + 20) == sec


def verify(read, edition, order):
    stages = [(f"secao-{sec}", [76, n], [x, y], 4, 8) for sec, (n, x, y) in enumerate(POINTS, 209)]
    screens = chain(
        read,
        edition,
        order,
        ROOT / "segundo-hall",
        "dois-titulos.sav",
        stages,
        build=BUILD,
        validate=validate,
    )
    for sec, (name, loc, point, *_) in enumerate(stages, 209):
        for e in (screens[f"entrada-{sec}"], screens[name + "-continue"]):
            check(e["secao"] == sec and e["kanto"] == 1, name)
            check(e["tela"]["grupo_numero"] == loc and e["tela"]["xy"] == point, name)
        story(slots(read(order + "/" + name + ".sav"))[1][1], True, True, True, order == "B")


if __name__ == "__main__":
    import sys

    if sys.argv[1:2] == ["--jogar"]:
        sys.argv.pop(1)
        execute(play, ROOT / "segundo-hall", "dois-titulos.sav", Regional, build=BUILD, validate=validate)
    else:
        package(verify, ROOT / "secoes", ["secao-209-continue"])
