"""Valida os três combates da seletiva, a celebração e a entrada na prisão."""

import struct

from conferir_crise import flags
from conferir_resgate import ROOT, block, chain, check, package, slots

STAGES = [
    ("campeao", [26, 4], [26, 67], 4, 8),
    ("prisao", [83, 21], [15, 34], 4, 8),
]


def battle(e, start, expected=1):
    name = e["duelo"]
    end = e["estado_final"]
    check(
        e["estado_inicial"] == start and e["ataques"] and e["adversarios"] and e["resultado"] == expected,
        name,
    )
    check([m["nivel"] for m in e["equipe"]] == [m[2] for m in start["equipe"]], name)
    check([m[:2] for m in end["equipe"]] == [m[:2] for m in start["equipe"]], name)
    check(end == dict(start, equipe=end["equipe"]), name)
    return e["treinador"]


def check_rounds(e, state):
    trainer = battle(e, state)
    if e["duelo"] == "comporta":
        check(trainer == 1588, "guarda")
    else:
        rounds = e["rodadas"]
        check(e["duelo"] == "seletiva" and len(rounds) == 3, "seletiva")
        check(
            trainer == rounds[0]["treinador"] and rounds[0]["adversarios"] == e["adversarios"], "abertura"
        )
        for r in rounds:
            check(r["resultado"] == 1 and 1802 <= r["treinador"] <= 1806, "resultado")
            check(len(r["adversarios"]) == len(r["equipe"]) == 6, "equipes")
            check(all(p["ps"] == p["maximo"] > 0 for p in r["equipe"]), "cura")
        check(rounds[0]["treinador"] != rounds[1]["treinador"], "grupo")
    return e["duelo"]


def verify(read, edition, order):
    screens = chain(
        read, edition, order, ROOT / "titas", "navio.sav", STAGES, ("seletiva", "comporta"), check_rounds
    )
    check(set(map(str, range(26, 31))) <= screens["convite"]["atores"].keys(), order)
    for i in range(1, 4):
        check(screens[f"rodada-{i}"]["tela"]["grupo_numero"] == [84, 1], order)
    for name, *_ in STAGES:
        b = block(slots(read(order + "/" + name + ".sav"))[1][1])
        check(flags(b, 0x1050) and flags(b, 0x1051), name)
        check(struct.unpack_from("<H", b, 0x2198 + 2 * 0xDB)[0] == 3, name)
        check(flags(b, 0x500 + 1588) == (name == "prisao"), name)
        check(not any(flags(b, 0x500 + n) for n in range(1570, 1588)), name)


if __name__ == "__main__":
    package(verify, ROOT / "seletiva", ["convite", "rodada-3", "comporta-luta", "prisao-continue"])
