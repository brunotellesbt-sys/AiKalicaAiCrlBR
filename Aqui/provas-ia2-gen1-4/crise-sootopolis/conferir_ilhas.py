"""Valida as provas de campanha do #226 sem precisar abrir o emulador."""

import json
import struct
import sys
from functools import partial

from conferir_criacao import (
    ROOMS,
    after_capture,
    boxed_species,
    chain,
    check,
    flags,
    package,
    slots,
    story,
)
from conferir_lorelei import verify as lorelei
from ilhas import BUILD, CASES, EON, MAP, ROOT, SHOWN_EON, SHOWN_MAP, validate

COVERS = {"lorelei": ["lorelei-luta"], "balcao": ["sem-entrega", "destinos"]}
STAGES = {
    "balcao": [("oldale", [2, 3], [1, 4]), ("lilycove", [13, 10], [8, 11])],
}


def inventory(data, blue, items, permits, shown, caught):
    b = story(data, True, True, True, blue)
    key = struct.unpack_from("<H", data, 0xB4)[0]
    tickets = [
        (i, q ^ key)
        for i, q in struct.iter_unpack("<HH", b[0xF10:0x1090])
        if 727 <= i <= 731
    ]
    check(tickets == [(i, 1) for i in items], "bolsa")
    check([flags(b, f) for f in (EON, MAP)] == permits, "autorização")
    check([flags(b, f) for f in (SHOWN_EON, SHOWN_MAP)] == shown, "embarque")
    check(struct.unpack_from("<H", b, 0x2198 + 2 * 0x3F)[0] == 0, "entrega pendente")
    check(struct.unpack_from("<H", b, 0x2198 + 2 * 0x83)[0] == 8, "Porygon")
    box = [boxed_species(data, 6 * 4096 + 4 + 80 * i) for i in range(7)]
    check(box == [351, *[r[0] for r in ROOMS], caught, 0], "PC")
    balls = [(i, q ^ key) for i, q in struct.iter_unpack("<HH", b[0x1090:0x10FC]) if i]
    check(balls == [(1, 4), (2, 2)], "bolas")


def verify(read, edition, order, *, case):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    _, folder, seed = CASES[case]
    if case == "lorelei":
        return lorelei(
            read, edition, order, setting=("corrigida", ROOT / folder, seed, BUILD)
        )

    blue = order == "B"
    stages = STAGES[case]
    screens = chain(
        read,
        edition,
        order,
        ROOT / folder,
        seed,
        [(*s, 4, 8) for s in stages],
        build=BUILD,
        validate=validate,
    )
    steps = json.loads(read(order + "/resultado.json"))["etapas"]
    for e in screens.values():
        check(e["tv"] == int(blue) and not e["kanto"], "cor e região")
    check(
        [e["posicionar"] for e in steps if "posicionar" in e]
        == [[2, 2, 2, 6], [0, 5, 12, 33]],
        "atalhos",
    )
    for name in ("balcao", "sem-entrega", "oldale-continue"):
        check(
            "4" not in screens[name]["atores"]
            and screens[name]["tela"]["xy"] == [1, 4],
            name,
        )
    check(screens["destinos"]["destinos"] == [0, 6], "Slateport e sair")
    for name, *_ in stages:
        for _, data in slots(read(f"{order}/{name}.sav")):
            inventory(data, blue, [727], [False, False], [False, False], 0)


if __name__ == "__main__":
    case = sys.argv.pop(1)
    package(partial(verify, case=case), ROOT / "ilhas-226" / case, COVERS[case])
