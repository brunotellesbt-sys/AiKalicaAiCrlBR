"""Confere as evoluções por local e por uso direto de pedra no mGBA."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "estabilidade-c/condicoes"))
from jogar_condicoes import main, play
from locais_385 import CASES


def play_at_site(g, scenario):
    case, site = scenario
    if site is None:
        return play(g, case)
    group, number, x, y = site.start
    g.warp((group, number), x, y)
    g.press(0, 80, 0)
    start = g.photo("partida")
    if site.direction:
        g.walk(site.direction)
        g.press(0, 120, 0)
    assert g.unlocked() and (*g.location(), *g.position()) == site.position
    location = g.photo("local")
    data = play(g, case)
    return dict(data, partida=start, local=location, volta=g.photo("volta"))


if __name__ == "__main__":
    main(CASES, play_at_site, __doc__)
