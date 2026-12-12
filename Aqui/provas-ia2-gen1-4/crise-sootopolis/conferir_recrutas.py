"""Cruza as vitórias do navio com os bits dos 18 recrutas na bateria."""

from conferir_seletiva import ROOT, battle, block, chain, check, flags, package, slots

STAGES = [
    ("recruta-1574", [24, 57], [8, 6], 4, 8),
    ("recruta-1578", [24, 62], [6, 2], 4, 8),
    ("recruta-1583", [24, 58], [24, 6], 4, 8),
    ("recruta-1586", [83, 21], [7, 22], 4, 8),
    ("recruta-1587", [83, 21], [23, 22], 4, 8),
]


def verify(read, edition, order):
    screens = chain(
        read, edition, order, ROOT / "seletiva", "prisao.sav", STAGES, range(1570, 1588), battle
    )
    for name, *_ in STAGES:
        n = int(name.split("-")[1])
        b = block(slots(read(order + "/" + name + ".sav"))[1][1])
        check(flags(b, 0x1050) and flags(b, 0x500 + 1588), name)
        check([i for i in range(1570, 1588) if flags(b, 0x500 + i)] == list(range(1570, n + 1)), name)
    for code in ["faltam-18", "faltam-1"]:
        check(screens[code]["tela"]["xy"] == [15, 11] and screens[code]["atores"]["1"] == [15, 10], code)
    check(screens["reentrada"]["tela"]["xy"] == [15, 34], order)
    seq = [
        "faltam-18",
        "recruta-1570-luta",
        "recruta-1583-continue",
        "reentrada",
        "recruta-1586-continue",
        "faltam-1",
        "recruta-1587-luta",
        "recruta-1587-continue",
    ]
    check([k for k in screens if k in seq] == seq, order)


if __name__ == "__main__":
    package(verify, ROOT / "recrutas", ["faltam-18", "reentrada", "faltam-1", "recruta-1587-luta"])
