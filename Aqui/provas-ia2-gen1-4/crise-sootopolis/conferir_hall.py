"""Autentica a bateria registrada pelo jogo na cerimônia e o Continue em casa."""

import struct

from conferir_seletiva import ROOT, battle, block, chain, check, flags, package, slots
from hall import SEEDS


def verify(read, edition, order):
    hoenn = order == "A"
    room, point, trainer = ([16, 11], [7, 5], 335) if hoenn else ([35, 80], [5, 4], 1194)
    screens = chain(
        read, edition, order, ROOT / "ligas", SEEDS[order], [("hall", room, point, 4, 8)], [trainer], battle
    )
    check(screens["cerimonia"]["tela"]["grupo_numero"] == room, order)
    previous, current = slots(read(order + "/hall.sav"))
    for slot, won in [(previous, False), (current, True)]:
        b = block(slot[1])
        check(flags(b, 0xB5A) == (won and hoenn) and flags(b, 0x1AC2) == (won and not hoenn), order)
        key = struct.unpack_from("<H", slot[1], 0xB4)[0]
        bag = struct.iter_unpack("<HH", b[0x560 : 0x560 + 4 * 620])
        count = sum(q ^ key for i, q in bag if i == 28)
        check(count == (6 if not won else (1 if hoenn else 5)), order)
    for n in range(6, 1 if hoenn else 5, -1):
        item = screens[f"pocao-{n}"]
        check(item["pocoes"] == [n, n - 1] and item["ps"][0] < item["ps"][1], order)


if __name__ == "__main__":
    package(verify, ROOT / "hall", ["campeao-luta", "cerimonia", "hall-continue"])
