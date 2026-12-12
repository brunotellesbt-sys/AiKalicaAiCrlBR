"""Audita os saves encadeados do mGBA sem distribuir ou executar as ROMs."""

import argparse
import json
import struct
import sys
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image
from seguir import CONTROLS, GYMS, HERE, SEED, digest, manifest, previous

sys.path.insert(0, str(HERE.parent / "campanha-portos"))
from conferir import GATES, PAYLOAD, ROUTES, badges, check, check_flash, duel, sections

# Cada guia aponta para uma missão regional. O teste das travas de portos
# exige uma visita separada à porta antes e depois da vitória.
STORY = {
    **{f"lua-{i}": i for i in range(1105, 1109)},
    "miguel": 933,
    "museu": 20,
    "chimney": 602,
    **{f"rocket-{i}": i for i in range(1497, 1506)},
    "silph": 1103,
    "shelly": 32,
    "ladrao": 1109,
    "ponte": 1110,
    "giovanni": 1102,
    "magma": 601,
    "matt": 30,
    "escada": 116,
    "trio": 588,
    "dupla": 734,
    "archie": 1548,
    "marowak": 0,
    **{f"torre-{i}": i for i in range(1123, 1126)},
    **{f"incursao-{i}": i for i in range(1478, 1497)},
}
FLAGS = {
    "silph": 0x181B,
    "escolha": 0x1165,
    "carta": 0xBD,
    "museu": 0x95,
    "chimney": 0x8B,
    "ladrao": 0x116F,
    "giovanni": 0x183C,
    "magma": 0x6F,
    "roubo": 0x61,
    "matt": 0x70,
    "escada": 0xBF,
    "dupla": 0x35E,
    "dive": 0x7B,
    "archie": 0x81,
    "marowak": 0x1814,
    "resgate": 0x19F5,
}
VARIABLES = {
    "silph": (0x4160, 1),
    "shelly": (0x40B3, 1),
    "ponte": (0x416B, 1),
    "magma": (0x40A0, 1),
    "roubo": (0x40A0, 2),
    "marowak": (0x4159, 1),
    "insignia-19": (0x4085, 7),
    "wally": (0x4085, 6),
    "antiga": (0x4085, 6),
    "vencido": (0x4085, 7),
    "escada": (0x409F, 1),
    "trio": (0x409F, 2),
    "dupla": (0x409F, 3),
    "dive": (0x40C6, 2),
    "archie": (0x40A2, 1),
}


def schedule(order):
    first, last = ("lua", "devon") if order == "A" else ("devon", "lua")
    cases = {
        "lua": "lua-1105 lua-1106 lua-1107 lua-1108 miguel escolha g8",
        "devon": "carta museu chimney g1",
    }
    return {
        "inicio": ROUTES["inicio-" + order],
        first: cases[first],
        last: cases[last],
        "eren": "v2 g3",
        "cassino": " ".join(f"rocket-{i}" for i in range(1497, 1506)),
        "tempo": f"shelly b5 p{0 if order == 'A' else 1} g5 v13",
        "kanto": "ladrao ponte giovanni " + ("g9 g10" if order == "A" else "g10 g9"),
        "magma": f"magma b7 p{3 if order == 'A' else 2} g7",
        "submarino": "roubo matt",
        "norman": "g4",
        "rival": "r0",
        "torre": "marowak torre-1123 torre-1124 torre-1125 resgate",
        **{
            stage: " ".join(f"incursao-{i}" for i in range(first, last + 1))
            for stage, first, last in [
                ("cidades", 1478, 1483),
                ("tunel", 1484, 1487),
                ("oeste", 1488, 1492),
                ("rotas", 1493, 1496),
            ]
        },
        "vinte": ("g11" if order == "A" else "g12") + " v12 r1",
        "vinteum": ("g12" if order == "A" else "g11") + " r2",
        "silph": "silph",
        "kanto8": "g13 g15" if order == "A" else "g15 g13",
        "revisita": "escada",
        "centro": "trio",
        "dupla": "dupla",
        "casa": "dive",
        "alianca": "archie",
        "clima": "clima",
    }


def slots(raw):
    def read(index):
        offsets = sections(raw, index)
        counter = struct.unpack_from("<I", raw, offsets[0] + 4092)[0]
        data = b"".join(raw[offsets[i] : offsets[i] + 4096] for i in range(15))
        return counter, data

    return sorted([read(0), read(1)])


def block(data):
    return b"".join(data[4096 * i : 4096 * i + PAYLOAD] for i in range(1, 5))


def transition(raw, step, last):
    name = step["save"]["map_id"]
    check_flash(raw, step)
    backup, current = slots(raw)
    check(backup == last and current[0] == last[0] + 1, name + " · o slot anterior foi substituído")
    new = block(current[1])
    old = block(last[1])

    def var(index):
        return struct.unpack_from("<H", new, 0x2198 + 2 * (index - 0x4000))[0]

    check(var(0x40DC) == step["estado"]["geometria"] == 11, name)
    flags = []
    if name in FLAGS:
        flags.append(FLAGS[name])
    if name in STORY and name not in ("marowak", "dupla", "archie"):
        flags.append(0x500 + STORY[name])
    if name == "silph":
        flags.extend([0x1984, 0x1A2B])
    if name == "museu":
        flags.append(0x515)
    if name == "trio":
        flags.extend([0x500 + 589, 0x500 + 590])
    if name == "dupla":
        flags.append(0x75)
    if name == "archie":
        flags.append(0x3C7)
        check(step["save"]["grupo_numero"] == [0, 43], name)
    if name == "dive":
        flags.append(0x12E)
        check(not new[0x1E30 + 0x3C7 // 8] & 128, name)
    for flag in flags:
        offset = 0x1E30 + flag // 8
        mask = 1 << (flag % 8)
        check(new[offset] & mask and not old[offset] & mask, f"{name} · flag {flag:#x}")
    if name in VARIABLES:
        index, value = VARIABLES[name]
        check(var(index) == value, f"{name} · variável {index:#x}")
    if name == "matt":
        check(var(0x4057) == 3 and var(0x4085) == 10 and not step["estado"]["insignias"][0] & 16, name)
    if name == "insignia-19":
        check(var(0x4057) == 5 and step["estado"]["insignias"][0] & 16, name)
    return current


def combat(event, start):
    name = event["duelo"]
    if name.startswith(("viajante-", "porto-", "reencontro-")):
        return duel(event, start)
    end = event["estado_final"]
    if name == "archie":
        check(event["oponente_b"] == 1549 and event["parceiro"] == 1624, name)
    initial = start
    if name == "dupla":
        check(event["oponente_b"] == 514 and event["parceiro"] == 1623 and len(start["equipe"]) == 6, name)
        initial = dict(start, equipe=start["equipe"][:3])
    check(event["estado_inicial"] == initial and event["ataques"] and event["adversarios"], name)
    check([m["nivel"] for m in event["equipe"]] == [p[2] for p in initial["equipe"]], name)
    check([p[:2] for p in start["equipe"]] == [p[:2] for p in end["equipe"]], name)
    expected = dict(start, equipe=end["equipe"])
    if name.startswith("lider-"):
        index = int(name.split("-")[1])
        check(event["treinador"] == GYMS[index]["leader"] and event["resultado"] in (1, 2), name)
        code = None
        if event["resultado"] == 1:
            masks = start["insignias"].copy()
            masks[index // 8] |= 1 << (index % 8)
            expected["insignias"] = masks
            check(badges(end) == badges(start) + 1, name)
            code = f"g{index}"
    else:
        check(event["treinador"] == STORY[name] and event["resultado"] == 1, name)
        code = name
    check(expected == end, name + " · progresso")
    return code


def stages(order):
    result = schedule(order)
    result["repeticao"] = "wally"
    result.update(pai="g4", visita="dive")
    result.update({"invisivel": "dive", "casa-antes": "ausente", "casa-depois": "ausente"})
    result.update(junta="g4", brawly="g1", flannery="g3")
    if order == "A":
        result.update(lava="g3", petalburg="g4", steven="dive")
        result.update(primeira="wally", antiga="antiga", vencido="vencido")
    return result


def verify(read, ed, order, stage, expected, rows, counts):
    path = f"{order}/{stage}/"
    data = json.loads(read(path + "resultado.json"))
    source = previous(stage, order)
    seed = HERE.parent / CONTROLS[stage] if stage in CONTROLS else SEED
    raw = read(f"{order}/{source}") if source else seed.read_bytes()
    check((data["edicao"], data["ordem"], data["trecho"]) == (ed, order, stage), path)
    check(
        data["bateria"] == (source or seed.name) and data["bateria_sha256"] == digest(raw),
        path + " · origem",
    )
    check(data["rom_sha256"] == manifest(stage)[ed]["rom_sha256"], path + " · ROM")
    slot = slots(raw)[1]
    steps = data["etapas"]
    buttons = data["controles"]
    check(buttons and all(0 <= k < 1024 and n > 0 and w >= 0 for k, n, w in buttons), path)
    start = steps[0]["estado"]
    check(steps[0]["tela"]["arquivo"] == "partida.png" and start["geometria"] == 11, path)
    if source:
        folder = source.split("/")[0]
        prior = json.loads(read(f"{order}/{folder}/resultado.json"))["etapas"]
        (index,) = (
            i for i, e in enumerate(prior) if e.get("save", {}).get("arquivo") == source.split("/")[1]
        )
        check(prior[index + 1]["estado"] == start, path)
        if stage in schedule(order):
            check(index == len(prior) - 2, path)
    elif stage == "inicio":
        check(
            start["insignias"] == [5, 64, 6] and start["portos"] == 0 and start["viajantes"] == 0x201, path
        )
    observed = []
    pending = None
    last = 0
    for i, e in enumerate(steps):
        at = e.get("tela", e).get("entrada", last)
        check(last <= at <= len(buttons), path + " · comando")
        last = at
        if "tela" in e:
            shot = e["tela"]
            name = shot["arquivo"]
            with Image.open(BytesIO(read(path + name))) as img:
                check(
                    img.size == (240, 160) and img.format == "PNG" and len(img.getcolors(38400)) > 1,
                    path + name,
                )
            counts["telas"] += 1
            if name.startswith("ginasio-"):
                _, gym, action = name.split("-")
                blocked = action == "bloqueado.png"
                dest = GYMS[int(gym)]["city_id" if blocked else "room_id"]
                check(e["estado"] == start and shot["grupo_numero"] == list(divmod(dest, 256)), path + name)
                if blocked:
                    check(GATES[badges(start)] == (start["portos"] & 15).bit_count(), name)
                    observed.append("b" + gym)
                    counts["travas"] += 1
                elif badges(start) in GATES:
                    check(
                        observed[-2] == "b" + gym
                        and (start["portos"] & 15).bit_count() == GATES[badges(start)] + 1,
                        name,
                    )
        if "duelo" in e:
            name = e["duelo"]
            check(pending is None and steps[i + 1]["tela"]["arquivo"] == name + "-luta.png", path + name)
            code = combat(e, start)
            if code:
                observed.append(code)
            final = i + 2
            trainer = str(e["treinador"])
            if name == "museu":
                check(
                    steps[final]["segundo_treinador"] == 21
                    and steps[final + 1]["tela"]["arquivo"] == "museu-segundo.png",
                    path,
                )
                trainer = "20 + 21"
                counts["vitórias"] += 1
                final += 2
            if name == "trio":
                for t in (589, 590):
                    check(
                        steps[final]["treinador_seguinte"] == t
                        and steps[final + 1]["tela"]["arquivo"] == f"trio-{t}.png",
                        path,
                    )
                    final += 2
                    counts["vitórias"] += 1
                    trainer += f" + {t}"
            if name == "archie":
                trainer += " + 1549"
            if name == "dupla":
                trainer += " + 514"
                check(steps[i - 1]["tela"]["arquivo"] == "selecao.png", path)
            if name == "marowak":
                check(e["adversarios"][0]["especie"] == 105, path)
            check(steps[final]["tela"]["arquivo"] == name + "-fim.png", path + name)
            won = e["resultado"] == 1
            counts["vitórias" if won else "derrotas"] += 1
            outcome = "vitória" if won else "derrota"
            levels = " ".join(str(mon["nivel"]) for mon in e["equipe"])
            if stage in schedule(order):
                rows.append(
                    f"{ed}\t{order}\t{stage}\t{badges(start)}\t{name}\t{trainer}\t{levels}\t{outcome}\n"
                )
            start = e["estado_final"]
            pending = name
        if "save" in e:
            save = e["save"]
            tag = save["map_id"]
            if pending is None:
                check(
                    tag
                    in (
                        "carta",
                        "escolha",
                        "roubo",
                        "resgate",
                        "wally",
                        "antiga",
                        "vencido",
                        "dive",
                        "ausente",
                        "clima",
                    ),
                    path,
                )
                observed.append(tag)
            elif pending.startswith("lider-"):
                _, gym, attempt = pending.split("-")
                check(tag == (f"insignia-{badges(start)}" if won else f"derrota-{gym}-{attempt}"), path)
            else:
                check(tag == pending, path)
            resumed = steps[i + 1]
            check(e["estado"] == start == resumed["estado"], path + tag)
            check(
                resumed["tela"]["arquivo"] == tag + "-continue.png"
                and resumed["tela"]["grupo_numero"] == save["grupo_numero"]
                and resumed["tela"]["xy"] == save["depois_continue"],
                path + tag,
            )
            prior_slot = slot
            slot = transition(read(path + save["arquivo"]), e, slot)
            if stage in ("brawly", "flannery", "lava") or (
                stage in ("devon", "eren") and tag.startswith("insignia-")
            ):

                def petalburg(entry):
                    return struct.unpack_from("<H", block(entry[1]), 0x2198 + 2 * 0x85)[0]

                check(petalburg(slot) == petalburg(prior_slot) + int(stage in ("devon", "eren")), path)
            pending = None
            counts["saves"] += 1
    check(
        observed == expected.split() and last == len(buttons) and not pending and "save" in steps[-2],
        f"{path} {observed}",
    )
    if stage in ("invisivel", "casa", "visita", "steven", "casa-antes", "casa-depois"):
        photos = [
            (e["tela"]["arquivo"], e["steven"], e["oculto"], e["casa"]) for e in steps if "steven" in e
        ]
        if stage in ("casa-antes", "casa-depois"):
            check(photos == [("ausente.png", [], True, 0 if stage == "casa-antes" else 2)], path)
        else:
            present = stage in ("casa", "visita", "steven")
            check(
                photos
                == [
                    ("conversa.png", [[3, 6]] if present else [], False, 1),
                    ("retorno.png", [[6, 5]] if present else [], False, 2),
                    ("dive-continue.png", [[6, 5]] if present else [], False, 2),
                ],
                path,
            )
    if stage == "clima":
        check(
            start["insignias"] == [191, 255, 255]
            and steps[-1]["tela"]["grupo_numero"] == [0, 6]
            and steps[-1]["tela"]["xy"] == [38, 10],
            path,
        )
        check(
            [e["tela"]["arquivo"] for e in steps if "tela" in e]
            == ["partida.png", "guia-proxima.png", "pista-proxima.png", "clima-continue.png"],
            path,
        )
    if stage == "vinteum":
        check(
            start["insignias"] == [191, 95, 255]
            and start["portos"] == 0x6D4F
            and start["viajantes"] == 0x368D
            and start["reencontros"] == 0x6D67,
            path,
        )
    if stage == "kanto8":
        check(start["insignias"] == [191, 255, 255], path)
    return slot[0]


def files(directory):
    yield "resultado.json"
    for step in json.loads((directory / "resultado.json").read_bytes())["etapas"]:
        for key in ("tela", "save"):
            if key in step:
                yield step[key]["arquivo"]


def package(folder, ed):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for order in "AB":
            for stage in stages(order):
                directory = folder / f"{ed}-{order}" / stage
                for f in sorted(set(files(directory))):
                    z.writestr(
                        ZipInfo(f"{order}/{stage}/{f}"),
                        (directory / f).read_bytes(),
                        compress_type=ZIP_DEFLATED,
                        compresslevel=9,
                    )
    return buf.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--empacotar", type=Path)
    args = p.parse_args()
    rows = ["edição\tordem\ttrecho\tinsígnias antes\tcombate\tID\tníveis da equipe\tresultado\n"]
    outputs = {}
    for ed in ("Normal", "Hard"):
        name = ed + ".zip"
        outputs[name] = package(args.empacotar, ed) if args.empacotar else (HERE / name).read_bytes()
        with ZipFile(BytesIO(outputs[name])) as z:
            seen = set()

            def read(name, seen=seen):
                seen.add(name)
                return z.read(name)

            for order in "AB":
                main_counts = Counter()
                side_counts = Counter()
                for stage, expected in stages(order).items():
                    group = main_counts if stage in schedule(order) else side_counts
                    verify(read, ed, order, stage, expected, rows, group)
                print(ed, order, dict(main_counts), "controles", dict(side_counts))
            check(seen == set(z.namelist()) and len(seen) == len(z.namelist()), name)
    outputs["batalhas.tsv"] = "".join(rows).encode()
    outputs["SHA256SUMS"] = "".join(f"{digest(data)}  {name}\n" for name, data in outputs.items()).encode()
    for name, data in outputs.items():
        if args.empacotar:
            (HERE / name).write_bytes(data)
        else:
            check(data == (HERE / name).read_bytes(), name)
    print("Campanhas verificadas")


if __name__ == "__main__":
    main()
