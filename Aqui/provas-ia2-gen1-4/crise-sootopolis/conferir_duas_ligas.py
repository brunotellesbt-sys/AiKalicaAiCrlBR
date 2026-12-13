"""Audita a escolha da TV, a região de cada Continue e a segunda Elite."""

import struct

from conferir_seletiva import ROOT, battle, block, chain, check, flags, package, slots
from duas_ligas import BUILD, HOENN_TITLE, KANTO_TITLE, validate


def regions(screens):
    for name, event in screens.items():
        group = event["tela"]["grupo_numero"][0]
        section = {0: 0, 1: 0, 16: 15, 35: 137, 47: 97}[group]
        check(event["secao"] == section and event["kanto"] == int(group in (35, 47)), name + " · região")


def home(screens, event, blue):
    for name in ("mae", "familia-continue", "revisita"):
        e = screens[name]
        check(e["tela"]["grupo_numero"] == [1, 0] and e["tela"]["xy"] == [2, 5], name)
        check(e["atores"]["1"] == [2, 6], name)
    for name in ("bilhete", "tv", "cor", "escolha", "birch"):
        check((name in screens) == event, name)
    check(("azul" in screens) == (event and blue), "azul")
    out = screens["saida"]
    check(out["tela"]["grupo_numero"] == [0, 9] and out["tela"]["xy"] == [5, 9], "saída")
    check(("8" in out["atores"]) == event, "Birch")
    if event:
        check(screens["birch"]["tela"]["grupo_numero"] == [1, 4], "laboratório")


def story(data, hoenn, kanto, received, blue):
    b = block(data)
    check(flags(b, HOENN_TITLE) == hoenn and flags(b, KANTO_TITLE) == kanto, "títulos")
    check(flags(b, 0xFF) == flags(b, 0x123) == received, "TV")
    key = struct.unpack_from("<H", data, 0xB4)[0]
    items = struct.iter_unpack("<HH", b[0xF10:0x1090])
    check([q ^ key for i, q in items if i == 727] == ([1] if received else []), "S.S. Ticket")
    color = struct.unpack_from("<H", b, 0x2198 + 2 * 0xD5)[0]
    check(color == int(received and blue), "cor da TV")
    return b


def verify(read, edition, order):
    hoenn = order == "B"
    start = 261 if hoenn else 1164
    group, room = (16, 0) if hoenn else (35, 75)
    targets = list(range(0x4FB, 0x4FF)) if hoenn else [0x11A9, 0x1801, 0x1802, 0x1803]
    stages = [
        ("familia", [1, 0], [2, 5], 4, 8),
        ("segunda-entrada-liga", [group, room], [6, 7], 4, 8),
    ]
    for n in range(4):
        y = 9 if not hoenn and n == 3 else 6
        stages.append((f"segunda-elite-{n + 1}", [group, room + n], [6, y], 4, 8))
    screens = chain(
        read,
        edition,
        order,
        ROOT / "retorno",
        "pos-jogo.sav",
        stages,
        range(start, start + 4),
        battle,
        build=BUILD,
        validate=validate,
    )
    regions(screens)
    home(screens, not hoenn, hoenn)
    check(screens["portaria"]["tela"]["grupo_numero"] == ([16, 10] if hoenn else [47, 0]), "portaria")
    for i, (name, *_) in enumerate(stages):
        old, new = slots(read(order + "/" + name + ".sav"))
        if i == 0:
            story(old[1], not hoenn, hoenn, False, hoenn)
        b = story(new[1], not hoenn, hoenn, not hoenn, hoenn)
        check([f for f in targets if flags(b, f)] == targets[: max(0, i - 1)], name)


if __name__ == "__main__":
    package(verify, ROOT / "segunda-liga", ["bilhete", "cor", "birch", "segunda-elite-4-continue"])
