"""Confere as baterias e as capturas da escolta até a 24ª insígnia."""

import json
import struct
from io import BytesIO
from zipfile import ZipFile

from conferir_crise import (
    GYM_BUILD,
    ROOT,
    block,
    check,
    digest,
    package,
    slots,
    transition,
)
from PIL import Image
from verificar_v11 import combat

BEACH = [99, 0]
PORT = [76, 40]
STAGES = [
    ("desembarque", BEACH, [7, 19], 1, 0),
    ("ausencia", PORT, [8, 12], 1, 0),
    ("salvos", BEACH, [17, 8], 2, 0),
    ("escolta", BEACH, [11, 14], 2, 0),
    ("adiar", BEACH, [6, 19], 2, 0),
    ("porto", PORT, [8, 12], 4, 0),
    ("insignia-24", [14, 0], [23, 8], 4, 0),
]


def chain(
    read,
    edition,
    order,
    source,
    seed,
    expected,
    battles=(),
    verify_fight=combat,
    *,
    build=GYM_BUILD,
    validate=transition,
    after_event=None,
):
    path = f"{order}/"
    data = json.loads(read(path + "resultado.json"))
    with ZipFile(source / (edition + ".zip")) as z:
        raw = z.read(path + seed)
        previous = json.loads(z.read(path + "resultado.json"))["etapas"]
    check((data["edicao"], data["ordem"]) == (edition, order), path)
    check(data["rom_sha256"] == build[edition]["rom_sha256"], path)
    check(data["bateria"] == path + seed and data["bateria_sha256"] == digest(raw), seed)
    slot = slots(raw)[1]
    last = next(s for s in previous if s.get("save", {}).get("arquivo") == seed)
    state = last["estado"]
    steps = data["etapas"]
    origin = last["save"]["depois_continue"]
    start_map = last["save"]["grupo_numero"]
    if seed == "hall.sav":
        state = dict(state, geometria=12)
        origin = [6, 6]
        start_map = [1, 1]
    check(steps[0]["estado"] == state and steps[0]["tela"]["xy"] == origin, seed)
    check(
        steps[0]["tela"]["grupo_numero"] == start_map and steps[0]["tela"]["arquivo"] == "partida.png", seed
    )
    keys = data["controles"]
    check(keys and all(0 <= k < 1024 and hold > 0 and wait >= 0 for k, hold, wait in keys), path)
    n = index = 0
    screens = {}
    fought = []
    for i, e in enumerate(steps):
        shot = e.get("tela", {})
        pos = shot.get("entrada", e.get("entrada", index))
        check(index <= pos <= len(keys), path)
        index = pos
        if shot:
            name = shot["arquivo"]
            with Image.open(BytesIO(read(path + name))) as picture:
                check(
                    picture.format == "PNG"
                    and picture.size == (240, 160)
                    and len(picture.getcolors(38400)) > 1,
                    name,
                )
            check(name.endswith(".png") and name[:-4] not in screens, name)
            screens[name[:-4]] = e
        if "duelo" in e:
            fought.append(verify_fight(e, state))
            state = e["estado_final"]
        if "save" not in e:
            continue
        name, loc, point, rescue, titans = expected[n]
        if after_event is not None:
            state = after_event(name, state)
        save = e["save"]
        f = path + name + ".sav"
        resumed = steps[i + 1]
        check(save["map_id"] == name and save["arquivo"] == name + ".sav", f)
        check(e["estado"] == resumed["estado"] == state, f)
        check(resumed["tela"]["arquivo"] == name + "-continue.png", f)
        check(save["grupo_numero"] == loc and save["depois_continue"] == point, f)
        # O registro automático fica na sala da cerimônia. Continue abre em casa.
        if name == "hall":
            check(e["automatico"], f)
            loc, point = [1, 1], [6, 6]
        check(resumed["tela"]["grupo_numero"] == loc and resumed["tela"]["xy"] == point, f)
        check(resumed["surf"] == (name == "escolta"), f)
        slot = validate(read(f), e, slot)
        b = block(slot[1])
        for k, field, target in [(0xE5, "resgate", rescue), (0x9B, "titas", titans)]:
            check(
                struct.unpack_from("<H", b, 0x2198 + 2 * k)[0] == resumed[field] == target, f + " " + field
            )
        n += 1
    check(n == len(expected) and index == len(keys) and fought == list(battles), path)
    check(steps[-1]["estado"] == state and state["insignias"] == [255] * 3, path)
    print(edition, order, n, "saves,", len(screens), "telas")
    return screens


def verify(read, edition, order):
    screens = chain(read, edition, order, ROOT, "rayquaza.sav", STAGES, ("g6",))
    check(screens["partida"]["estado"]["insignias"] == [191, 255, 255], order)
    seq = [
        "oferta",
        "interromper",
        "retomar",
        "luffy",
        "manaphy",
        "naufragos",
        "escolta-continue",
        "sinal",
        "adiar-continue",
        "aceitar",
        "lugia",
        "articuno",
        "zapdos",
        "moltres",
        "kyogre",
        "chegada-porto",
        "porto-continue",
        "ginasio-6-aberto",
        "lider-6-1-luta",
        "insignia-24-continue",
    ]
    check([s for s in screens if s in seq] == seq, order)
    check(
        screens["manaphy"]["surf"] and not ({"4", "5"} & screens["escolta-continue"]["atores"].keys()),
        order,
    )
    for label, points in [
        ("manaphy", {"3": [12, 13]}),
        ("adiar-continue", {"8": [3, 20]}),
        ("lugia", {"6": [11, 20], "8": [3, 22]}),
        ("articuno", {"9": [9, 16], "8": [3, 20]}),
        ("zapdos", {"10": [11, 16], "8": [3, 17]}),
        ("moltres", {"11": [10, 17], "4": [7, 17], "5": [8, 17]}),
        ("kyogre", {"7": [12, 16]}),
    ]:
        check(
            screens[label]["tela"]["grupo_numero"] == BEACH
            and points.items() <= screens[label]["atores"].items(),
            label,
        )
    check(
        "6" not in screens["adiar-continue"]["atores"] and screens["chegada-porto"]["resgate"] == 3, order
    )


if __name__ == "__main__":
    package(verify, ROOT / "resgate", ["escolta-continue", "sinal", "moltres", "lider-6-1-luta"])
