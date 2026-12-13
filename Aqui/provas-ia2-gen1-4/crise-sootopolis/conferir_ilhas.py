"""Valida as provas de campanha dos PRs #226 e #228 sem precisar abrir o emulador."""

import json
import struct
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
from ilhas import EON, MAP, ROOT, SHOWN_EON, SHOWN_MAP, scenario, settings, validate

COVERS = {
    "viagem": ["entrega", "batalha-381", "batalha-151", "destinos"],
    "lorelei": ["lorelei-luta"],
    "balcao": ["sem-entrega", "destinos"],
}
STAGES = {
    "viagem": [
        ("eon", [2, 3], [1, 4]),
        ("lati", [26, 10], [13, 12]),
        ("porto", [13, 10], [8, 11]),
        ("mapa", [13, 10], [8, 11]),
        ("mew", [26, 57], [15, 13]),
        ("retorno", [13, 10], [8, 11]),
    ],
    "balcao": [("oldale", [2, 3], [1, 4]), ("lilycove", [13, 10], [8, 11])],
}


def inventory(data, blue, stage):
    items = [727] + ([728] if stage >= 1 else []) + ([731] if stage >= 4 else [])
    permits = [stage >= 1, stage >= 4]
    shown = [stage >= 2, stage >= 5]
    lati = 380 if blue else 381
    b = story(data, True, True, True, blue)
    key = struct.unpack_from("<H", data, 0xB4)[0]
    tickets = [(i, q ^ key) for i, q in struct.iter_unpack("<HH", b[0xF10:0x1090]) if 727 <= i <= 731]
    check(tickets == [(i, 1) for i in items], "bolsa")
    check([flags(b, f) for f in (EON, MAP)] == permits, "autorização")
    check([flags(b, f) for f in (SHOWN_EON, SHOWN_MAP)] == shown, "embarque")
    check(struct.unpack_from("<H", b, 0x2198 + 2 * 0x3F)[0] == 0, "entrega pendente")
    check(struct.unpack_from("<H", b, 0x2198 + 2 * 0x83)[0] == 8, "Porygon")
    box = [boxed_species(data, 6 * 4096 + 4 + 80 * i) for i in range(8)]
    check(
        box == [351, *[r[0] for r in ROOMS], lati if stage >= 2 else 0, 151 if stage >= 5 else 0, 0], "PC"
    )
    check([flags(b, f) for f in (0x1C9, 0x1CA)] == shown, "captura")
    check(not flags(b, 0x1C8) and not flags(b, 0x1C7), "nocaute")
    balls = [(i, q ^ key) for i, q in struct.iter_unpack("<HH", b[0x1090:0x10FC]) if i]
    check(balls == [(1, 4), (2, 2)], "bolas")


def verify(read, edition, order, *, case, version=226):
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    _, folder, seed, build = settings(case, version)
    if case == "lorelei":
        return lorelei(read, edition, order, setting=("corrigida", folder, seed, build))

    blue = order == "B"
    stages = STAGES[case]

    def update(name, state):
        if name in ("lati", "mew"):
            return after_capture(read(f"{order}/{name}.sav"), state)
        return state

    screens = chain(
        read,
        edition,
        order,
        folder,
        seed,
        [(*s, 4, 8) for s in stages],
        build=build,
        validate=validate,
        after_event=update,
    )
    steps = json.loads(read(order + "/resultado.json"))["etapas"]
    for e in screens.values():
        check(e["tv"] == int(blue) and not e["kanto"], "cor e região")
    check(
        [e["posicionar"] for e in steps if "posicionar" in e] == [[2, 2, 2, 6], [0, 5, 12, 33]],
        "atalhos",
    )
    assisted = case == "viagem"
    check(
        [e["preparar"] for e in steps if "preparar" in e]
        == (["distribuicao-eon", "old-sea-map-e-autorizacao"] if assisted else []),
        "requisitos",
    )
    check(
        [e["master_balls_adicionadas"] for e in steps if "master_balls_adicionadas" in e]
        == ([1, 1] if assisted else []),
        "Master Balls",
    )
    for i, (name, *_) in enumerate(stages):
        for j, (_, data) in enumerate(slots(read(f"{order}/{name}.sav"))):
            inventory(data, blue, i + j if assisted else 0)
    if assisted:
        check(
            screens["balcao"]["atores"]["4"] == [1, 2] and screens["balcao"]["pendente"] == 1,
            "distribuição",
        )
        check(screens["eon-continue"]["pendente"] == 0, "entrega")
        for name, point, where in (
            ("southern", [13, 22], [26, 9]),
            ("faraway", [13, 38], [26, 56]),
            ("retorno-sul", [8, 11], [13, 10]),
            ("retorno-faraway", [8, 11], [13, 10]),
        ):
            shot = screens[name + "-chegada"]["tela"]
            check(shot["xy"] == point and shot["grupo_numero"] == where, name)
        check([e["especie"] for e in steps if "especie" in e] == [380 if blue else 381, 151], "espécies")
        check(screens["destinos"]["destinos"] == [0, 2, 5, 6], "volta a Lilycove")
        check(screens["cancelar"]["tela"]["grupo_numero"] == [13, 10], "cancelamento")
        return
    for name in ("balcao", "sem-entrega", "oldale-continue"):
        check(
            "4" not in screens[name]["atores"] and screens[name]["tela"]["xy"] == [1, 4],
            name,
        )
    check(screens["destinos"]["destinos"] == [0, 6], "Slateport e sair")


if __name__ == "__main__":
    case, version = scenario()
    package(partial(verify, case=case, version=version), ROOT / f"ilhas-{version}" / case, COVERS[case])
