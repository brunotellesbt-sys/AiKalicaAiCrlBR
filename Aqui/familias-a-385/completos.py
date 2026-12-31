"""Usar o menu de substituição de golpes e conferir as duas formas de Dudunsparce."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "estabilidade-c/condicoes"))
from jogar_condicoes import PARTY, main, play, prepare
from familias_385 import FULL


def team(b, case):
    for _ in range(1024):
        prepare(b, case)
        if case.source != 206 or (b.c.read32(PARTY) % 100 == 0) == (case.target == 1374):
            break
    else:
        raise AssertionError("Dunsparce sem a personalidade procurada")


def complete(g, case):
    return play(g, case, prepare_team=team, keep_new=True)


if __name__ == "__main__":
    main(FULL, complete, __doc__)
