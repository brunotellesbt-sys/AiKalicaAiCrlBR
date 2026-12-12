"""Confere na Flash os três selos, a aparição de Groudon e a trava do navio."""

from conferir_crise import flags
from conferir_resgate import ROOT, block, chain, check, package, slots

CAVE = [83, 3]
STAGES = [
    ("estrela", [98, 31], [17, 21], 4, 1),
    ("recusa", CAVE, [6, 7], 4, 1),
    ("maria", CAVE, [6, 7], 4, 2),
    ("rose", CAVE, [15, 16], 4, 3),
    ("sina", CAVE, [15, 7], 4, 4),
    ("fundador", CAVE, [10, 8], 4, 7),
    ("titas", CAVE, [8, 10], 4, 8),
    ("navio", [24, 66], [36, 3], 4, 8),
]


def verify(read, edition, order):
    screens = chain(read, edition, order, ROOT / "resgate", "insignia-24.sav", STAGES)
    seq = [
        "pista-estrela",
        "victory-road",
        "camara",
        "eren",
        "jirachi",
        "estrela-continue",
        "volta",
        "pista-titas",
        "entrada",
        "ordem",
        "rose-antes",
        "adiar-maria",
        "recusa-continue",
        "regirock",
        "maria-continue",
        "regice",
        "rose-continue",
        "registeel",
        "sina-continue",
        "regigigas",
        "fundador-continue",
        "groudon",
        "titas-continue",
        "saida",
        "pista-seletiva",
        "navio-continue",
    ]
    check(list(screens) == ["partida", *seq], order)
    for name, value in [("pista-estrela", 0), ("pista-titas", 1), ("pista-seletiva", 8)]:
        e = screens[name]
        check(
            e["tela"]["grupo_numero"] == [24, 66] and e["atores"]["5"] == [37, 3] and e["titas"] == value,
            name,
        )
    for name, actors in [
        ("jirachi", {"2": [17, 20], "3": [15, 19]}),
        ("rose-antes", {"3": [15, 15]}),
        ("regirock", {"2": [6, 6]}),
        ("regice", {"3": [15, 15]}),
        ("registeel", {"4": [15, 6]}),
        ("regigigas", {"7": [10, 7]}),
        ("fundador-continue", {"8": [8, 9]}),
    ]:
        check(actors.items() <= screens[name]["atores"].items(), name)
    for name in ["estrela-continue", "titas-continue"]:
        check(set(screens[name]["atores"]) == {"255"}, name)
    check(not set("568") & screens["regigigas"]["atores"].keys(), order)
    check(screens["volta"]["tela"]["xy"] == [38, 4] and screens["saida"]["tela"]["xy"] == [20, 20], order)
    saved = block(slots(read(order + "/navio.sav"))[1][1])
    check(not flags(saved, 0x1050) and saved[0x2198 + 2 * 0xFE : 0x2198 + 2 * 0xFF] == bytes(2), order)


if __name__ == "__main__":
    package(verify, ROOT / "titas", ["jirachi", "rose-antes", "fundador-continue", "pista-seletiva"])
