"""Confere o confronto final, as celas e as recompensas na Flash."""

import struct

from conferir_seletiva import ROOT, battle, block, chain, check, flags, package, slots

STAGES = [
    ("galactic", [83, 21], [15, 11], 4, 8),
    ("liberdade", [24, 66], [36, 3], 4, 8),
]


def finale(e, state):
    check(battle(e, state) == 1563 and e["duelo"] == "galactic", "Mars")
    check(e["etapas"] == list(range(8)), "progressão")
    rounds = e["rodadas"]
    check([r["etapa"] for r in rounds] == list(range(4)), "rodadas")
    check([r["treinador"] for r in rounds] == [1563, 1565, 1567, None], "oponentes")
    check([(r["segundo"], r["parceiro"]) for r in rounds[:2]] == [(1566, 1625), (1564, 1626)], "duplas")
    check(all(r["resultado"] == 1 for r in rounds), "vitórias")
    last = rounds[3]["adversarios"]
    check(len(last) == 1 and last[0]["especie"] == 487, "Giratina")
    return e["duelo"]


def check_items(data, complete):
    b = block(data)
    key = struct.unpack_from("<H", data, 0xB4)[0]
    bag = list(struct.iter_unpack("<HH", b[0x560 : 0x560 + 4 * 620]))
    for item in (792, 794, 793):
        check([q ^ key for i, q in bag if i == item] == ([1] if complete else []), str(item))
    check(struct.unpack_from("<H", b, 0x2198 + 2 * 0xFE)[0] == (7 if complete else 0), "Galactic")
    check(all(flags(b, 0x500 + i) for i in range(1570, 1589)) and flags(b, 0x1050), "navio")


def verify(read, edition, order):
    screens = chain(
        read, edition, order, ROOT / "recrutas", "recruta-1587.sav", STAGES, ("galactic",), finale
    )
    for name, *_ in STAGES:
        previous, active = slots(read(order + "/" + name + ".sav"))
        check_items(previous[1], name == "liberdade")
        check_items(active[1], True)
        check(screens[name + "-continue"]["premios"] == [1, 1, 1], name)
    check(screens["partida"]["premios"] == [0, 0, 0], order)
    for i, name in enumerate(["eren", "luffy", "cyrus", "giratina"]):
        check(screens[name]["galactic"] == i, name)
    for name, x in [("centro", 15), ("oeste", 6), ("leste", 24)]:
        e = screens[name]
        check(
            e["galactic"] == 7 and e["tela"]["grupo_numero"] == [83, 21] and e["tela"]["xy"] == [x, 5], name
        )
        check(set(e["atores"]) == {"255"}, name)
    check(
        screens["soleira"]["tela"]["xy"] == [15, 35]
        and screens["retorno"]["tela"]["grupo_numero"] == [24, 66],
        order,
    )


if __name__ == "__main__":
    package(verify, ROOT / "galactic", ["eren", "luffy", "giratina", "centro", "liberdade-continue"])
