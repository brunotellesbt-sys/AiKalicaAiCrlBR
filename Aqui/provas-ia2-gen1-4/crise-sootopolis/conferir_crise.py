"""Verifica a sequência que continua os ZIPs do #198. Não precisa de ROM."""

import argparse
import json
import struct
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from crise import GYM_BUILD, HERE, digest
from PIL import Image
from verificar_v11 import block, check, files, slots, transition

ROOT = Path(__file__).resolve().parent
STAGES = [
    ("kecleon", [0, 35], 1, 0),
    ("entrada", [24, 37], 2, 0),
    ("wallace", [24, 42], 3, 0),
    ("pilar", [24, 78], 4, 0),
    ("dragao", [24, 85], 5, 1),
    ("rayquaza", [0, 7], 5, 3),
]


def flags(block1, k):
    return bool(block1[0x1E30 + k // 8] & (1 << (k % 8)))


def verify(read, edition, order):
    path = f"{order}/"
    data = json.loads(read(path + "resultado.json"))
    source = path + "clima/clima.sav"
    with ZipFile(HERE / (edition + ".zip")) as z:
        raw = z.read(source)
        last = json.loads(z.read(path + "clima/resultado.json"))["etapas"][-1]
    check((data["edicao"], data["ordem"]) == (edition, order), path)
    check(data["rom_sha256"] == GYM_BUILD[edition]["rom_sha256"], path)
    check(data["bateria"] == source and data["bateria_sha256"] == digest(raw), source)
    slot = slots(raw)[1]
    check(not flags(block(slot[1]), 0x11D), source)
    steps = data["etapas"]
    state = steps[0]["estado"]
    check(state == last["estado"] and state["insignias"] == [191, 255, 255], source)
    keys = data["controles"]
    check(keys and all(0 <= k < 1024 and hold > 0 and wait >= 0 for k, hold, wait in keys), path)
    index = 0
    screens = {}
    battle = False
    n = 0
    for i, e in enumerate(steps):
        shot = e.get("tela", {})
        pos = shot.get("entrada", e.get("entrada", index))
        check(index <= pos <= len(keys), path)
        index = pos
        if shot:
            image = shot["arquivo"]
            with Image.open(BytesIO(read(path + image))) as picture:
                check(
                    picture.format == "PNG"
                    and picture.size == (240, 160)
                    and len(picture.getcolors(38400)) > 1,
                    image,
                )
            screens[image] = shot["grupo_numero"]
        if "duelo" in e:
            check(not battle and n == 0 and e["duelo"] == "kecleon" and e["treinador"] == 0, path)
            check(e["resultado"] == 1 and e["adversarios"][0]["especie"] == 352 and e["ataques"], path)
            check(e["estado_inicial"] == state, path)
            end = e["estado_final"]
            check(dict(state, equipe=end["equipe"]) == end, path)
            check([m[:2] for m in state["equipe"]] == [m[:2] for m in end["equipe"]], path)
            state = end
            battle = True
        if "save" not in e:
            continue
        name, location, town, pillar = STAGES[n]
        f = path + name + ".sav"
        check(battle and e["save"]["map_id"] == name and e["save"]["arquivo"] == name + ".sav", f)
        resumed = steps[i + 1]
        check(e["estado"] == resumed["estado"] == state, f)
        check(
            resumed["tela"]["arquivo"] == name + "-continue.png"
            and resumed["tela"]["grupo_numero"] == location == e["save"]["grupo_numero"],
            f,
        )
        check(resumed["tela"]["xy"] == e["save"]["depois_continue"], f)
        slot = transition(read(f), e, slot)
        b = block(slot[1])
        check(struct.unpack_from("<H", b, 0x2198 + 2 * 0x5E)[0] == town, f)
        check(struct.unpack_from("<H", b, 0x2198 + 2 * 0xCA)[0] == pillar, f)
        for k, value in [(0x11D, True), (0x133, n >= 1), (0x137, n >= 2), (0x53, n < 5), (0xB80, n < 5)]:
            check(flags(b, k) == value, f + " " + hex(k))
        n += 1
    check(n == len(STAGES) and index == len(keys), path)
    for name, location in [
        ("confronto", [0, 7]),
        ("steven", [0, 7]),
        ("escolha", [24, 42]),
        ("topo", [24, 85]),
        ("voo", [0, 7]),
        ("ceu", [0, 7]),
        ("guia-resgate", [0, 6]),
        ("pista-resgate", [0, 6]),
    ]:
        check(screens[name + ".png"] == location, name)
    check(steps[-1]["estado"] == state and steps[-1]["tela"]["xy"] == [38, 10], path)
    print(edition, order, n, "saves,", len(screens), "telas")


def package(verify, root, captures):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empacotar", type=Path)
    args = parser.parse_args()
    if args.empacotar:
        root.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for ed in ("Normal", "Hard"):
        archive = ed + ".zip"
        if args.empacotar:
            buf = BytesIO()
            with ZipFile(buf, "w") as z:
                for order in "AB":
                    folder = args.empacotar / ed / order
                    for name in sorted(set(files(folder))):
                        z.writestr(
                            ZipInfo(order + "/" + name),
                            (folder / name).read_bytes(),
                            compress_type=ZIP_DEFLATED,
                            compresslevel=9,
                        )
            outputs[archive] = buf.getvalue()
        else:
            outputs[archive] = (root / archive).read_bytes()
        with ZipFile(BytesIO(outputs[archive])) as z:
            seen = set()

            def read(name, seen=seen):
                seen.add(name)
                return z.read(name)

            for order in "AB":
                verify(read, ed, order)
            check(sorted(seen) == sorted(z.namelist()), archive)
            if ed == "Hard":
                for name in captures:
                    outputs[name + ".png"] = z.read("A/" + name + ".png")
    outputs["SHA256SUMS"] = "".join(f"{digest(raw)}  {name}\n" for name, raw in outputs.items()).encode()
    for name, raw in outputs.items():
        if args.empacotar:
            (root / name).write_bytes(raw)
        else:
            check((root / name).read_bytes() == raw, name)


if __name__ == "__main__":
    package(verify, ROOT, ["confronto", "escolha", "voo", "guia-resgate"])
