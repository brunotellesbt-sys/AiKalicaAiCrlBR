"""Lê os 30 pares de duelos do #228 e confere a planilha sem emulador."""

import argparse
import json
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

from conferir_crise import ROOT, check, digest
from ilhas import HARDEN
from niveis import CASES, battery_bytes, team

FOLDER = ROOT / "niveis-228"
ROLLS = (123, 456, 789)
MAPS = [[37, 22], [0, 21], [0, 27], [37, 31], [24, 54], [37, 35], [37, 56], [0, 38]]
SIZES = [2, 2, 3, 3, 5, 5, 6, 6]
NAMES = ("resultado.json", "origem.png", "duelo-luta.png", "duelo-fim.png")


def verify(data, edition, idx, roll):
    source, _, badges, bit, trainer, level = CASES[idx]
    check(data["edicao"] == edition and data["rom_sha256"] == HARDEN[edition]["rom_sha256"], "edição")
    check(data["bateria"] == source and data["bateria_sha256"] == digest(battery_bytes(source)), source)
    check(data["semente"] == roll and len(bytes.fromhex(data["equipe_sha256"])) == 32, "sorteio")
    steps = data["etapas"]
    before = steps[0]["estado"]
    check(before["texto"] == 2 and sum(b.bit_count() for b in before["insignias"]) == badges, "insígnias")
    check(not before["viajantes"] & (1 << bit), "vitória anterior")
    check(
        [s["posicionar"] for s in steps if "posicionar" in s] == ([[37, 32, 23, 9]] if bit == 7 else []),
        "posição",
    )
    screens = [s["tela"] for s in steps if "tela" in s]
    check([s["arquivo"] for s in screens] == list(NAMES[1:]), "telas")
    check(screens[1]["grupo_numero"] == MAPS[idx], "mapa")
    controls = data["controles"]
    check(
        controls and all(0 <= key < 1024 and hold > 0 and wait >= 0 for key, hold, wait in controls),
        "controles",
    )
    check(
        0 <= screens[0]["entrada"] < screens[1]["entrada"] < screens[2]["entrada"] == len(controls),
        "ordem",
    )
    (duel,) = [s for s in steps if "duelo" in s]
    check(duel["treinador"] == trainer and duel["resultado"] in (1, 2) and duel["ataques"], "combate")
    players = duel["equipe"]
    check([(m["especie"], m["nivel"]) for m in players] == team(level), "níveis")
    rivals = duel["adversarios"]
    check(len(rivals) == SIZES[idx], "tamanho")
    check(all(p["ps"] == p["maximo"] > 0 and any(p["golpes"]) for p in players + rivals), "PS e golpes")
    initial, final = duel["estado_inicial"], duel["estado_final"]
    check(initial == dict(before, equipe=initial["equipe"]), "progressão anterior")
    check([p[2] for p in initial["equipe"]] == [m["nivel"] for m in players], "formação")
    check([p[:2] for p in initial["equipe"]] == [p[:2] for p in final["equipe"]], "integrantes")
    wins = initial["viajantes"] | ((1 << bit) if duel["resultado"] == 1 else 0)
    check(
        final == dict(initial, equipe=final["equipe"], viajantes=wins) == steps[-1]["estado"], "vitórias"
    )
    return duel


def pair(results):
    left, right = results
    a, b = [next(e for e in data["etapas"] if "duelo" in e) for data in results]
    check(
        left["equipe_sha256"] == right["equipe_sha256"] and a["equipe"] == b["equipe"],
        "equipes diferentes",
    )
    check(a["estado_inicial"] == b["estado_inicial"], "partidas diferentes")
    formations = [[(m["especie"], m["nivel"]) for m in d["adversarios"]] for d in (a, b)]
    check(formations[0] == formations[1], "sorteios diferentes")
    return " ".join(f"{species}/{level}" for species, level in formations[0])


def surf_control(base, data):
    # Mesmo sorteio, mesmos PS, mesmos indivíduos e uma troca de golpe.
    check(base["equipe_sha256"] == data["antes_surf_sha256"], "equipe antes de Surf")
    check(base["equipe_sha256"] != data["equipe_sha256"], "troca de golpe")
    original, trial = [next(e for e in d["etapas"] if "duelo" in e) for d in (base, data)]
    check(original["estado_inicial"] == trial["estado_inicial"], "formação de Surf")
    expected = deepcopy(original["equipe"])
    moves = expected[0]["golpes"]
    moves[moves.index(55)] = 57
    check(
        expected == trial["equipe"] and original["adversarios"] == trial["adversarios"],
        "controle de Surf",
    )
    check(trial["ataques"][0][2] == 57 and original["ataques"][0][2] == 55, "seleção do golpe")


def package(directory):
    rows = ["insígnias\tduelo\tID\tsemente\tníveis do jogador\tadversários (espécie/nível)\tNormal\tHard"]
    outputs = {}
    reference = {}
    tests = [(i, False) for i in range(len(CASES))] + [(0, True), (1, True)]
    for idx, surf in tests:
        _, _, badges, _, trainer, level = CASES[idx]
        title = (
            ("Eren" if trainer < 1557 else "Luffy")
            + " "
            + str(trainer - (1550 if trainer < 1557 else 1556))
        )
        if surf:
            title += " com Surf"
        filename = f"{trainer}-surf.zip" if surf else f"{trainer}.zip"
        if directory:
            buf = BytesIO()
            with ZipFile(buf, "w") as z:
                for edition in HARDEN:
                    for roll in ROLLS:
                        for name in NAMES:
                            path = (
                                (directory / "surf" if surf else directory)
                                / edition
                                / str(trainer)
                                / str(roll)
                                / name
                            )
                            z.writestr(
                                ZipInfo(f"{edition}/{roll}/{name}"),
                                path.read_bytes(),
                                compress_type=ZIP_DEFLATED,
                                compresslevel=9,
                            )
            outputs[filename] = buf.getvalue()
        else:
            outputs[filename] = (FOLDER / filename).read_bytes()
        with ZipFile(BytesIO(outputs[filename])) as z:
            check(len(z.namelist()) == 2 * len(ROLLS) * len(NAMES), filename)
            for roll in ROLLS:
                results, outcomes = [], []
                for edition in ("Normal", "Hard"):
                    prefix = f"{edition}/{roll}/"
                    data = json.loads(z.read(prefix + NAMES[0]))
                    duel = verify(data, edition, idx, roll)
                    if surf:
                        surf_control(reference[idx, edition, roll], data)
                    else:
                        check("antes_surf_sha256" not in data, "grupo de referência")
                        reference[idx, edition, roll] = data
                    results.append(data)
                    outcomes.append("vitória" if duel["resultado"] == 1 else "derrota")
                    for name in NAMES[1:]:
                        with Image.open(BytesIO(z.read(prefix + name))) as im:
                            check(
                                im.format == "PNG"
                                and im.size == (240, 160)
                                and len(im.getcolors(38400)) > 1,
                                name,
                            )
                levels = " ".join(str(n) for _, n in team(level))
                rows.append(
                    "\t".join(
                        [str(badges), title, str(trainer), str(roll), levels, pair(results), *outcomes]
                    )
                )
    outputs["duelos.tsv"] = ("\n".join(rows) + "\n").encode()
    outputs["SHA256SUMS"] = "".join(f"{digest(raw)}  {name}\n" for name, raw in outputs.items()).encode()
    for name, raw in outputs.items():
        if directory:
            FOLDER.mkdir(exist_ok=True)
            (FOLDER / name).write_bytes(raw)
        else:
            check((FOLDER / name).read_bytes() == raw, name)
    print("30 pares de duelos, 60 resultados e 180 telas conferidos.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--empacotar", type=Path)
    package(parser.parse_args().empacotar)
