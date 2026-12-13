"""Compara os dois finais, os registros do PC e o consumo das quatro Master Balls."""

import json
import struct
from runpy import run_path

from conferir_duas_ligas import ROOT, block, chain, check, flags, package, slots, story
from criacao import BUILD, ROOMS, validate

boxed_species = run_path(str(ROOT.parent / "creation-porygon/conferir.py"))["boxed_species"]
CHAPTER = [
    ("recusa", [15, 2], [9, 4], 4, 8),
    ("memorias", [83, 11], [6, 13], 4, 8),
    ("teclado", [15, 2], [5, 4], 4, 8),
    ("oracao", [15, 2], [6, 4], 4, 8),
]
QUARTET = [
    ("483", [97, 27], [12, 25], 4, 8),
    ("484", [97, 28], [5, 6], 4, 8),
    ("487", [97, 29], [4, 17], 4, 8),
    ("493", [97, 30], [14, 4], 4, 8),
]
EVENTS = {
    "adiar": 0,
    "aceitar": 1,
    "inicio": 2,
    "lembranca": 3,
    "pergunta": 4,
    "audiencia": 5,
    "erro": 5,
    "meio": 6,
    "esquerda": 7,
    "direita": 8,
    "epilogo": 8,
}


def storage(data, n, blue):
    b = story(data, True, True, True, blue)
    key = struct.unpack_from("<H", data, 0xB4)[0]
    bag = [(i, q ^ key) for i, q in struct.iter_unpack("<HH", b[0x1090:0x10FC]) if i]
    check(bag == [(1, 4), (2, 2)] + ([(4, 4 - n)] if 0 < n < 4 else []), "bolas")
    box = [boxed_species(data, 6 * 4096 + 4 + 80 * i) for i in range(5)]
    check(box == [351, *[r[0] for r in ROOMS[:n]], *([0] * (4 - n))], "PC")
    for i, (_, flag, *_) in enumerate(ROOMS):
        check(flags(b, flag) == (i < n), f"captura {flag:#x}")


def after_capture(raw, state):
    # A captura pode dar experiência ao líder. Leia o nível no SAV.
    # validate_save confronta também as identidades e os cinco reservas.
    party = state["equipe"]
    level = block(slots(raw)[1][1])[0x238 + 84]
    check(level - party[0][2] in (0, 1), "nível após a captura")
    return dict(state, equipe=[[*party[0][:2], level], *party[1:]])


def verify(read, edition, order):
    if not __debug__:
        raise RuntimeError("Execute sem -O para verificar os registros do PC")
    blue = order == "B"
    stages = (QUARTET + CHAPTER if blue else CHAPTER + QUARTET) + [("criacao", [83, 11], [11, 9], 4, 8)]
    quest = {"recusa": 0, "memorias": 3, "teclado": 6, "oracao": 8, "criacao": 8}
    quest.update({name: 0 if blue else 8 for name, *_ in QUARTET})

    def update(name, state):
        state = dict(state, porygon=quest[name])
        if name.isdigit():
            return after_capture(read(order + "/" + name + ".sav"), state)
        return state

    screens = chain(
        read,
        edition,
        order,
        ROOT / "segundo-hall",
        "dois-titulos.sav",
        stages,
        build=BUILD,
        validate=validate,
        after_event=update,
    )
    steps = json.loads(read(order + "/resultado.json"))["etapas"]
    check(
        [e["master_balls_adicionadas"] for e in steps if "master_balls_adicionadas" in e] == [4], "atalho"
    )
    completed = [
        (name[:-4], e["estado"]["porygon"]) for name, e in screens.items() if name.endswith("-fim")
    ]
    check(completed == list(EVENTS.items()), "sequência")
    for name, e in screens.items():
        sec = {0: 0, 1: 0, 15: 14, 83: 42, 97: 42}[e["tela"]["grupo_numero"][0]]
        check(e["secao"] == sec and not e["kanto"], name)
    n = 0
    for name, loc, point, *_ in stages:
        old, new = slots(read(order + "/" + name + ".sav"))
        storage(old[1], n, blue)
        if name.isdigit():
            n += 1
            duel = screens["batalha-" + name]
            check(duel["especie"] == int(name), name)
            for part in ("encontro", "batalha", "bola", "captura"):
                shot = screens[f"{part}-{name}"]["tela"]
                check(shot["grupo_numero"] == loc and shot["xy"] == point, name)
            check("1" not in screens[name + "-continue"]["atores"], name)
            check(screens["volta-" + name]["tela"]["grupo_numero"] == [83, 11], name)
        storage(new[1], n, blue)
    check({"5", "6"} <= screens["oracao-continue"]["atores"].keys(), "dois Porygon")
    check("6" in screens["criacao-continue"]["atores"], "epílogo")


if __name__ == "__main__":
    package(
        verify, ROOT / "criacao", ["teclado-continue", "oracao-continue", "batalha-493", "criacao-continue"]
    )
