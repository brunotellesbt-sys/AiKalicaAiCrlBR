"""Compara o duelo pela porta e após Continue, com um só título em cada ordem."""

import json
import sys
from functools import partial

from duas_ligas import BUILD, MOD, ROOT, Regional, execute, validate
from ligas import KANTO, advance, ice_beam

# isort: split
from seguir import UP, A

PUBLIC = json.loads((MOD / "gen1-4-fachadas-tutor/manifest.json").read_bytes())


def scenario():
    for tag in ("porta", "publica"):
        if "--" + tag in sys.argv:
            sys.argv.remove("--" + tag)
            return tag, ROOT / "retorno", "pos-jogo.sav", PUBLIC
    build = BUILD
    if "--integrada" in sys.argv:
        sys.argv.remove("--integrada")
        build = json.loads((MOD / "gen1-4-escadas-ligas/manifest.json").read_bytes())
    return "corrigida", ROOT / "lorelei-publica", "entrada.sav", build


def duel(g, *, mode):
    if mode != "corrigida":
        g.heal()
        g.locate(KANTO, (4, 3))
        g.step(UP)
        advance(g, False, 0, "indigo-")
        if mode == "publica":
            g.checkpoint("entrada")
    assert g.location() == (35, 75) and g.position() == (6, 7)
    assert g.c.read8(0x030067D1) == (mode != "publica")
    g.step(UP)
    g.press(UP, 1, 18)
    g.press(A, wait=115)
    g.capture("fala")
    result = g.fight("lorelei", move_selector=ice_beam)
    # Na pública reiniciada, o jogo consulta o título de Hoenn.
    rematch = (g.meta["ordem"] == "A") == (mode == "publica")
    assert result["treinador"] == (1470 if rematch else 1164)


if __name__ == "__main__":
    mode, folder, source, build = scenario()
    execute(partial(duel, mode=mode), folder, source, Regional, build=build, validate=validate)
