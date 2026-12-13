"""Joga o segundo título e volta à família na mesma partida."""

from conferir_crise import flags
from conferir_resgate import block
from duas_ligas import (
    BUILD,
    HOENN_TITLE,
    KANTO_TITLE,
    ROOT,
    Regional,
    execute,
    mother,
    verify_save,
)
from hall import Champion, hall


class SecondChampion(Champion, Regional):
    pass


def validate(raw, step, last):
    title = None
    if step["save"]["map_id"] == "hall":
        title = KANTO_TITLE if flags(block(last[1]), HOENN_TITLE) else HOENN_TITLE
    return verify_save(raw, step, last, previous_version=12, second_title=title)


def play(g):
    hall(g, hoenn=g.meta["ordem"] == "B")
    mother(g, second=True)
    g.checkpoint("dois-titulos")
    assert g.flag(HOENN_TITLE) and g.flag(KANTO_TITLE)


if __name__ == "__main__":
    execute(
        play, ROOT / "segunda-liga", "segunda-elite-4.sav", SecondChampion, build=BUILD, validate=validate
    )
