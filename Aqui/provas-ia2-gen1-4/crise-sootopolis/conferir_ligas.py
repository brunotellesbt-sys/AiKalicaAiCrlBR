"""Compara as duas portarias antes e depois da seletiva e verifica os quatro duelos."""

import sys

from conferir_seletiva import ROOT, battle, block, chain, check, flags, package, slots


def doors(screens, cleared):
    h = screens["hoenn-porta"]
    k = screens["kanto-porta"]
    check(h["tela"]["grupo_numero"] == [16, 10] and h["tela"]["xy"] == [9, 3], "Ever Grande")
    check(k["tela"]["grupo_numero"] == [47, 0] and k["tela"]["xy"] == [4, 3], "Indigo")
    guards = [h["atores"]["3"], h["atores"]["4"], k["atores"]["4"]]
    check(guards == ([[8, 2], [11, 2], [5, 3]] if cleared else [[9, 2], [10, 2], [4, 2]]), "portarias")


def control(read, edition, order):
    screens = chain(read, edition, order, ROOT / "titas", "navio.sav", [])
    doors(screens, False)


def verify(read, edition, order):
    hoenn = order == "A"
    start = 261 if hoenn else 1164
    room = [16, 0] if hoenn else [35, 75]
    targets = list(range(0x4FB, 0x4FF)) if hoenn else [0x11A9, 0x1801, 0x1802, 0x1803]
    stages = []
    wins = []
    battles = []
    if hoenn:
        stages.extend(
            [
                ("entrada-liga", room, [6, 7], 4, 8),
                ("elite-1", room, [6, 6], 4, 8),
                ("derrota", [16, 10], [3, 4], 4, 8),
            ]
        )
        wins.extend([0, 1, 0])
        battles.extend([(261, 1), (262, 2)])
    prefix = "volta-" if hoenn else ""
    stages.append((prefix + "entrada-liga", room, [6, 7], 4, 8))
    wins.append(0)
    for n in range(4):
        stages.append(
            (f"{prefix}elite-{n + 1}", [room[0], room[1] + n], [6, 9 if not hoenn and n == 3 else 6], 4, 8)
        )
        wins.append(n + 1)
        battles.append((start + n, 1))

    def challenge(e, state):
        lost = hoenn and e["duelo"] == "elite-2"
        trainer = battle(e, state, 2 if lost else 1)
        if trainer == 261:
            attacks = [m for p, a, m in e["ataques"] if p == 260 and a == 331]
            if e["duelo"] == "elite-1":
                check(attacks.count(57) >= 2, "Surf")
            else:
                check(attacks == [58], "Ice Beam")
        return trainer, e["resultado"]

    screens = chain(read, edition, order, ROOT / "galactic", "liberdade.sav", stages, battles, challenge)
    doors(screens, True)
    for i, (name, *_) in enumerate(stages):
        b = block(slots(read(order + "/" + name + ".sav"))[1][1])
        check(flags(b, 0x1050) and flags(b, 0x107), name)
        check([flag for flag in targets if flags(b, flag)] == targets[: wins[i]], name)


if __name__ == "__main__":
    if "--controle" in sys.argv:
        sys.argv.remove("--controle")
        package(control, ROOT / "portarias", ["hoenn", "kanto"])
    else:
        package(
            verify,
            ROOT / "ligas",
            ["hoenn-porta", "kanto-porta", "derrota-continue", "volta-elite-4-continue"],
        )
