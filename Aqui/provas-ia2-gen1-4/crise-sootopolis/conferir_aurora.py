"""Confere a entrega única do AuroraTicket, o triângulo e Deoxys no PC."""

import json
import struct

from conferir_criacao import (
    BUILD,
    ROOT,
    after_capture,
    boxed_species,
    chain,
    check,
    flags,
    package,
    slots,
    story,
    validate,
)

STAGES = [
    ("aurora", [14, 9], [2, 3], 4, 8),
    ("deoxys", [26, 58], [15, 11], 4, 8),
    ("lilycove", [0, 5], [12, 33], 4, 8),
]
POINTS = [
    [15, 13],
    [12, 14],
    [15, 9],
    [19, 13],
    [13, 11],
    [17, 11],
    [15, 13],
    [12, 14],
    [18, 14],
    [15, 14],
    [15, 11],
]


def verify(read, edition, order):
    if not __debug__:
        raise RuntimeError("Execute sem -O para verificar o PC")

    def update(name, state):
        return after_capture(read(order + "/deoxys.sav"), state) if name == "deoxys" else state

    screens = chain(
        read,
        edition,
        order,
        ROOT / "segundo-hall",
        "dois-titulos.sav",
        STAGES,
        build=BUILD,
        validate=validate,
        after_event=update,
    )
    steps = json.loads(read(order + "/resultado.json"))["etapas"]
    check(
        [e["master_balls_adicionadas"] for e in steps if "master_balls_adicionadas" in e] == [1], "atalho"
    )
    for name in ("recusar", "aceitar", "repetir"):
        check(
            screens[name]["tela"]["grupo_numero"] == [14, 9] and screens[name]["tela"]["xy"] == [2, 3], name
        )
    for name in ("ilha", "retorno"):
        check(
            screens[name]["tela"]["grupo_numero"] == [26, 59] and screens[name]["tela"]["xy"] == [8, 4],
            name,
        )
    puzzle = [e["tela"]["xy"] for name, e in screens.items() if name.startswith("triangulo-")]
    check(puzzle == POINTS, "triângulo")
    check(screens["batalha-386"]["especie"] == 386, "Deoxys")
    for i, (name, *_) in enumerate(STAGES):
        old, new = slots(read(f"{order}/{name}.sav"))
        for j, (_, data) in enumerate((old, new), i):
            b = story(data, True, True, True, order == "B")
            key = struct.unpack_from("<H", data, 0xB4)[0]
            ticket = [q ^ key for item, q in struct.iter_unpack("<HH", b[0xF10:0x1090]) if item == 730]
            check(ticket == ([1] if j else []) and flags(b, 0xBCB) == (j > 0), "AuroraTicket")
            check(flags(b, 0x1AF) == flags(b, 0x1AD) == (j >= 2), name)
            box = [boxed_species(data, 6 * 4096 + 4 + 80 * k) for k in range(3)]
            check(box == [351, 386 if j >= 2 else 0, 0], "PC de Deoxys")
            balls = [(item, q ^ key) for item, q in struct.iter_unpack("<HH", b[0x1090:0x10FC]) if item]
            check(balls == [(1, 4), (2, 2)], "bolas")


if __name__ == "__main__":
    package(verify, ROOT / "aurora", ["aceitar", "triangulo-10", "batalha-386", "lilycove-continue"])
