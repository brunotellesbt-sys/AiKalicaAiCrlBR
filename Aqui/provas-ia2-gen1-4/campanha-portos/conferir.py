"""Confere as duas edições sem abrir o emulador nem distribuir as ROMs."""

import argparse
import json
import struct
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from jornada import GYMS, HERE, MOD, ROOT, SEEDS, digest
from PIL import Image
from verificar import PAYLOAD, check, checksum, sections, validate_save

# Cada letra designa uma ordem dentro do mesmo intervalo. As marcas de
# bloqueio precedem o duelo no porto e a reabertura da mesma porta.
ROUTES = {
    "inicio-A": "v3 g16 b20 p1 g20 v7 g19 g21 g22 b23 p2 g23 v10",
    "inicio-B": "v3 g19 b20 p0 g20 v7 g22 g21 g16 b23 p3 g23 v10",
    "meio-A": "v2 p0 p1 g21 b19 p3 g19 v13 g22 g23 b20 p2 g20",
    "meio-B": "v2 p3 p2 g22 b19 p1 g19 v13 g21 g23 b20 p0 g20",
    "final": "v12",
    "pos": "p3 p1 p0 p2",
    "hoenn": "r0 r1 r2",
    "kanto": "r0 r1 r2",
    "solo": "r0 r1 r2",
    "red": "r0 r1 r2",
}
VISITS = {3: (5, 1552), 7: (7, 1558), 10: (11, 1559), 2: (13, 1553), 13: (15, 1560), 12: (20, 1554)}
GATES = {6: 0, 10: 1, 14: 2, 17: 3}
START = {"inicio": 5, "meio": 13, "final": 20, "pos": 24, "hoenn": 24, "kanto": 24, "solo": 24, "red": 24}


def badges(state):
    return sum(v.bit_count() for v in state["insignias"])


def check_flash(raw, event):
    save = event["save"]
    state = event["estado"]
    name = save["arquivo"]
    validate_save(raw, save)
    check(all(state[k] == v for k, v in save["progresso"].items()), name)
    slots = [sections(raw, i) for i in (0, 1)]
    current = max(slots, key=lambda s: struct.unpack_from("<I", raw, s[0] + 4092)[0])
    for sector, offset in current.items():
        check(
            checksum(raw, offset) == struct.unpack_from("<H", raw, offset + 4086)[0],
            f"{name}, setor {sector}",
        )
    block = b"".join(raw[current[i] : current[i] + PAYLOAD] for i in range(1, 5))
    avatar = state["protagonista"]
    check(raw[current[0] + 0x98 : current[0] + 0x9A] == bytes([avatar, avatar ^ 0xA5]), name + " · perfil")
    check(struct.unpack_from("<H", raw, current[0] + 0x9A)[0] == state["portos"], name)
    for key, var in (("porygon", 0x4083), ("viajantes", 0x40FF), ("reencontros", 0x407F)):
        value = struct.unpack_from("<H", block, 0x2198 + 2 * (var - 0x4000))[0]
        check(state[key] == value, f"{name}, {key}")


def duel(event, previous):
    name = event["duelo"]
    kind, index, *_ = name.split("-")
    index = int(index)
    before = event["estado_inicial"]
    after = event["estado_final"]
    trainer = event["treinador"]
    won = event["resultado"] == 1
    check(event["resultado"] in (1, 2) and event["ataques"], name)
    check(all(m["especie"] > 0 and m["nivel"] > 0 and m["maximo"] > 0 for m in event["adversarios"]), name)
    check(before == previous, name + " · antes")
    check([m["nivel"] for m in event["equipe"]] == [p[2] for p in before["equipe"]], name + " · níveis")
    expected = dict(before, equipe=after["equipe"])
    check([p[:2] for p in before["equipe"]] == [p[:2] for p in after["equipe"]], name + " · equipe")
    if kind == "lider":
        check(trainer == GYMS[index]["leader"], name)
        if won:
            masks = before["insignias"].copy()
            masks[2] |= 1 << (index - 16)
            expected["insignias"] = masks
            check(badges(after) == badges(before) + 1, name)
        code = f"g{index}" if won else None
    elif kind == "viajante":
        check(won and (badges(before), trainer) == VISITS[index], name)
        check(not before["viajantes"] & (1 << index), name)
        expected["viajantes"] |= 1 << index
        code = f"v{index}"
    elif kind == "porto":
        port = int(name.split("-")[-1])
        mask = before["portos"] & 15
        check(won and trainer == 1304 + mask.bit_count() == 1303 + index, name)
        check(not mask & (1 << port) and len(event["adversarios"]) == (2, 2, 3, 4)[index - 1], name)
        expected["portos"] = 0x6D40 | mask | (1 << port)
        code = f"p{port}"
    else:
        wins = before["reencontros"]
        stage = 2 if index == 1 else int(bool(wins & 5))
        check(kind == "reencontro" and 1316 <= trainer < 1328 and (trainer - 1316) % 3 == stage, name)
        check(len(event["adversarios"]) == (5, 6, 5)[stage], name)
        local, visitor = {(1, 260): (1325, 1324), (1, 9): (1319, 1324), (3, 9): (1319, 1318)}[
            before["protagonista"], event["equipe"][0]["especie"]
        ]
        check(trainer == (visitor if index == 1 else local + stage), name + " · rival")
        mean = sum(m["nivel"] for m in event["equipe"]) // len(event["equipe"])
        check(all(mean - 5 <= m["nivel"] <= mean + 2 for m in event["adversarios"]), name + " · escala")
        if won:
            expected["reencontros"] = 0x6D60 | wins | (1 << index)
        code = f"r{index}"
    check(expected == after, name + " · progresso")
    return code


def verify(read, edition, route, totals):
    data = json.loads(read("resultado.json"))
    scenario = route.split("-")[0]
    seed = (HERE.parent / SEEDS[scenario]).resolve()
    check(
        data["bateria"] == str(seed.relative_to(ROOT))
        and data["bateria_sha256"] == digest(seed.read_bytes()),
        route,
    )
    manifest = json.loads((MOD / "gen1-4-rival-team-fix/validation.json").read_bytes())
    check(data["rom_sha256"] == manifest[edition]["campanha"]["output_sha256"], route)
    check(data["edicao"] == edition and data["cenario"] == scenario, route)
    if "-" in route:
        check(data["inversa"] == route.endswith("-B"), route)
    steps = data["etapas"]
    progress = steps[0]["estado"]
    check(badges(progress) == START[scenario] and progress["portos"] == progress["reencontros"] == 0, route)
    check(progress["protagonista"] == (3 if scenario == "kanto" else 1), route)
    party_size = 1 if scenario == "solo" else 6
    check(len(progress["equipe"]) == party_size, route)
    if scenario == "solo":
        check(len(data["controle_sem_reservas"]) == 6, route)
        first = next(e for e in steps if "duelo" in e)
        lead = data["controle_sem_reservas"][0]
        check(first["equipe"] == [dict(lead, ps=lead["maximo"])], route)
    observed = []
    pending = None
    controls = data["controles"]
    check(
        controls and all(0 <= key <= 1023 and hold > 0 and wait >= 0 for key, hold, wait in controls), route
    )
    last = 0
    for i, e in enumerate(steps):
        at = e.get("tela", e).get("entrada", last)
        check(last <= at <= len(controls), route)
        last = at
        if "tela" in e:
            shot = e["tela"]
            name = shot["arquivo"]
            with Image.open(BytesIO(read(name))) as img:
                check(
                    img.size == (240, 160) and img.format == "PNG" and len(img.getcolors(38400)) > 1, name
                )
            totals["telas"] += 1
            if name.startswith("ginasio-"):
                _, index, action = name.split("-")
                gym = GYMS[int(index)]
                state = e["estado"]
                check(state == progress, name)
                blocked = action == "bloqueado.png"
                map_id = gym["city_id" if blocked else "room_id"]
                check(shot["grupo_numero"] == list(divmod(map_id, 256)), name)
                if blocked:
                    check(GATES[badges(state)] == (state["portos"] & 15).bit_count(), name)
                    observed.append("b" + index)
                    totals["bloqueios"] += 1
                else:
                    check(action == "aberto.png", name)
                    if badges(state) in GATES:
                        check(
                            observed[-2] == "b" + index
                            and (state["portos"] & 15).bit_count() == GATES[badges(state)] + 1,
                            name,
                        )
                    totals["entradas"] += 1
        elif "duelo" in e:
            check(pending is None, route)
            if scenario == "pos":
                progress = dict(progress, porygon=1)
            code = duel(e, progress)
            if code:
                observed.append(code)
            pending = e
            progress = e["estado_final"]
            check(steps[i + 1]["tela"]["arquivo"] == e["duelo"] + "-luta.png", route)
            check(steps[i + 2]["tela"]["arquivo"] == e["duelo"] + "-fim.png", route)
            totals["vitórias" if e["resultado"] == 1 else "derrotas"] += 1
        elif "save" in e:
            save = e["save"]
            if save["map_id"] == "porygon":
                check(
                    scenario == "pos" and progress["portos"] == 0x6D4F and progress["porygon"] == 1, route
                )
                progress = dict(progress, porygon=2)
            else:
                check(pending is not None, route)
            check(e["estado"] == progress == steps[i + 1]["estado"], route)
            resumed = steps[i + 1]["tela"]
            check(
                resumed["arquivo"] == save["map_id"] + "-continue.png"
                and resumed["xy"] == save["depois_continue"]
                and resumed["grupo_numero"] == save["grupo_numero"],
                route,
            )
            check_flash(read(save["arquivo"]), e)
            pending = None
            totals["saves"] += 1
    check(observed == ROUTES[route].split() and pending is None and last == len(controls), route)
    if scenario == "pos":
        check(progress["porygon"] == 2, route)
    return data


def report_rows(data, route):
    names = {16: "Morty", 19: "Bugsy", 20: "Candice", 21: "Clair", 22: "Karen", 23: "Oak"}
    travelers = {3: "Eren 2", 7: "Luffy 2", 10: "Luffy 3", 2: "Eren 3", 13: "Luffy 4", 12: "Eren 4"}
    ports = ["Vermilion", "Slateport", "One Island", "Lavender"]
    stops = ["Pallet", "Rota 107", "Rota 19"]
    for e in data["etapas"]:
        if "duelo" not in e:
            continue
        kind, index, *other = e["duelo"].split("-")
        i = int(index)
        if kind == "lider":
            name = names[i]
        elif kind == "viajante":
            name = travelers[i]
        elif kind == "porto":
            name = "Leaf em " + ports[int(other[0])]
        else:
            hero = ("Red", "Leaf", "Brendan", "May")[(e["treinador"] - 1316) // 3]
            name = hero + (" em " if i == 0 else " na ") + stops[i]
        before = e["estado_inicial"]
        team = e["equipe"]
        enemy = e["adversarios"]
        values = (
            data["edicao"],
            route,
            badges(before),
            name,
            e["treinador"],
            " ".join(str(m["nivel"]) for m in team),
            " ".join(str(m["nivel"]) for m in enemy),
            "vitória" if e["resultado"] == 1 else "derrota",
            sum(m["ps"] > 0 for m in e["apos"]) if e["resultado"] == 1 else "—",
            e["duelo"] + "-luta.png",
        )
        yield "\t".join(map(str, values)) + "\n"


def package(folder, edition):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for route in ROUTES:
            case = route.split("-")[0]
            directory = folder / edition / (case + ("--reverse" if route.endswith("-B") else ""))
            if not directory.exists() and case in ("final", "pos"):
                directory = folder / edition / (case + "--reverse")
            result = directory / "resultado.json"
            files = {result.name}
            for e in json.loads(result.read_bytes())["etapas"]:
                for key in ("save", "tela"):
                    if key in e:
                        files.add(e[key]["arquivo"])
            for name in sorted(files):
                archive.writestr(
                    ZipInfo(route + "/" + name), (directory / name).read_bytes(), compress_type=ZIP_DEFLATED
                )
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empacotar", type=Path)
    args = parser.parse_args()
    sums = []
    pending_archives = {}
    rows = [
        "edição\ttrecho\tinsígnias antes\tduelo\tID\tníveis da equipe\tníveis adversários\tresultado\tde pé na vitória\tcaptura no trecho\n"
    ]
    for edition in ("Normal", "Hard"):
        path = HERE / (edition + ".zip")
        raw = package(args.empacotar, edition) if args.empacotar else path.read_bytes()
        sums.append(digest(raw) + "  " + path.name + "\n")
        with ZipFile(BytesIO(raw)) as z:
            totals = Counter()
            used = set()
            for route in ROUTES:

                def read(name, route=route, used=used):
                    full = route + "/" + name
                    used.add(full)
                    return z.read(full)

                data = verify(read, edition, route, totals)
                rows.extend(report_rows(data, route))
            check(sorted(used) == sorted(z.namelist()), edition)
            print(edition, dict(totals))
        if args.empacotar:
            pending_archives[path] = raw
    table = HERE / "batalhas.tsv"
    if args.empacotar:
        for path, raw in pending_archives.items():
            path.write_bytes(raw)
        table.write_text("".join(rows))
    check(table.read_text() == "".join(rows), table.name)
    hashes = HERE / "SHA256SUMS"
    if args.empacotar:
        hashes.write_text("".join(sums))
    check(hashes.read_text() == "".join(sums), "SHA-256")


if __name__ == "__main__":
    main()
