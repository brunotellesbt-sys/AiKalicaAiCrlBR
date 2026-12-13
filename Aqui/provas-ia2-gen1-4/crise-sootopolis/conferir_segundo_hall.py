"""Verifica os dois títulos, o bilhete e a escolha que persistiu após reiniciar."""

import struct

from conferir_duas_ligas import (
    BUILD,
    ROOT,
    battle,
    chain,
    check,
    home,
    package,
    regions,
    slots,
    story,
)
from segundo_hall import validate


def verify(read, edition, order):
    hoenn = order == "B"
    room, point, trainer = ([16, 11], [7, 5], 335) if hoenn else ([35, 80], [5, 4], 1194)
    outside = ([1, 4], [6, 5]) if hoenn else ([0, 9], [5, 9])
    stages = [
        ("hall", room, point, 4, 8),
        ("familia", [1, 0], [2, 5], 4, 8),
        ("dois-titulos", *outside, 4, 8),
    ]
    screens = chain(
        read,
        edition,
        order,
        ROOT / "segunda-liga",
        "segunda-elite-4.sav",
        stages,
        [trainer],
        battle,
        build=BUILD,
        validate=validate,
    )
    regions(screens)
    home(screens, hoenn, hoenn)
    check(screens["cerimonia"]["tela"]["grupo_numero"] == room, order)
    for i, (name, *_) in enumerate(stages):
        old, current = slots(read(order + "/" + name + ".sav"))
        b = story(current[1], True, True, i > 0 or not hoenn, hoenn)
        if i == 0:
            story(old[1], not hoenn, hoenn, not hoenn, hoenn)
            key = struct.unpack_from("<H", current[1], 0xB4)[0]
            bag = struct.iter_unpack("<HH", b[0x560:0xF10])
            count = sum(q ^ key for item, q in bag if item == 28)
            doses = list(range(5 if hoenn else 1, count, -1))
            check(doses and len(doses) == sum(name.startswith("pocao-") for name in screens), "Poções")
            for n in doses:
                event = screens[f"pocao-{n}"]
                check(event["pocoes"] == [n, n - 1] and event["ps"][0] < event["ps"][1], order)


if __name__ == "__main__":
    package(verify, ROOT / "segundo-hall", ["cerimonia", "hall-continue", "dois-titulos-continue"])
