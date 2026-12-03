"""Verify the timed crossings, original frame crops and indoor/outdoor controls."""
import csv
import gzip
import hashlib
import io
import json
import zipfile
from itertools import product
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
BASES = ("coastal-camera", "phione-frontier")
EDITIONS = ("Normal", "Hard")
HARBORS = (1, 11)
CONTROLS = (0, 2, 3, 12, 21, 23, 25)
OBSERVATIONS = (("origem", "entrada", "retorno_entrada", "retorno_origem"),
                ("saida", "mar", "continue", "retorno_saida"))


def check(condition, label):
    if not condition:
        raise ValueError(str(label))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image(archive, name):
    return Image.open(io.BytesIO(archive.read(name))).convert("RGB")


def verify():
    records = json.loads(gzip.decompress((HERE / "travessias.json.gz").read_bytes()))
    runs = {(r["base"], r["edicao"], r["versao"], r["periodo"], r["passagem"]): r for r in records}
    matrix = set()
    for base, ed, version, period in product(BASES, EDITIONS, ("antes", "depois"), ("dia", "noite")):
        routes = HARBORS
        if period == "noite" and base == "phione-frontier":
            routes = HARBORS + CONTROLS
        if period == "noite" and (base, version) == ("coastal-camera", "depois"):
            routes = range(34)
        matrix.update((base, ed, version, period, f"JourneyAtlasCoast{i:02}") for i in routes)
    check(len(records) == len(runs) and runs.keys() == matrix, "matriz de percursos")
    with (HERE / "divisas.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    table = {(r["base"], r["edicao"], r["versao"], r["periodo"], r["passagem"], r["destino"]): r for r in rows}
    check(len(rows) == len(table) == 2 * len(runs), "matriz de divisas")
    with zipfile.ZipFile(HERE / "recortes.zip") as archive:
        rgb = {name[:-4]: image(archive, name).tobytes() for name in archive.namelist()}
    check(all(h == digest(pixels) for h, pixels in rgb.items()), "pixels dos PNGs")
    for key, run in runs.items():
        base, ed, version, period, name = key
        points = run["pontos"]
        check(len(points) == 8 and run["contadores"] == [1, 2], key)
        check(points["mar"]["posicao"] == points["continue"]["posicao"]
              and points["origem"]["posicao"] == points["retorno_origem"]["posicao"], (key, "Continue"))
        for tag, p in points.items():
            check(p["fast_forward"] and p["hora"][0] == (12 if period == "dia" else 0), (key, tag, "hora"))
            check(len(p["fases"]) == 27 and set(p["fases"]) == set(range(8)) and len(p["hashes"]) == 8
                  and set(p["hashes"]) <= rgb.keys(), (key, tag, "amostras"))
            before = runs.get((base, ed, "antes", period, name))
            if before and version == "depois":
                old = before["pontos"][tag]
                check(all(old[s] == p[s] for s in ("tipo", "clima", "posicao", "grade_sha256", "recorte")), (key, tag))
                changed = name in ("JourneyAtlasCoast01", "JourneyAtlasCoast11") and period == "noite" and tag in (
                    "origem", "entrada", "saida", "mar")
                check((old["hashes"] != p["hashes"]) == changed, (key, tag, "mudança de RGB"))
        for j, seam in enumerate(run["divisas"]):
            tags = OBSERVATIONS[j]
            check(tuple(seam["observacoes"]) == tags, (key, tags))
            phases = set.intersection(*(set(points[s]["hashes"]) for s in tags))
            row = table[(*key, seam["destino"])]
            check(phases == set(seam["fases_iguais"]) and len(phases) == int(row["fases_rgb"])
                  and [int(row["canto_x"]), int(row["canto_y"])] == seam["canto_no_destino"], (key, "RGB"))
            if name in ("JourneyAtlasCoast01", "JourneyAtlasCoast11"):
                expected = 0 if (version, period) == ("antes", "noite") else 8
                check(len(phases) == expected, (key, "porto"))
            if base == "coastal-camera" and version == "depois":
                check(len(phases) == 8, (key, "regressão nos recifes"))
    shots = json.loads((HERE / "telas.json").read_bytes())
    with zipfile.ZipFile(HERE / "telas.zip") as frames:
        check(len(shots) == len(frames.namelist()) == 40, "capturas")
        for shot in shots:
            im = image(frames, shot["arquivo"])
            check(im.size == (240, 160) and digest(im.crop(shot["recorte"]).tobytes()) == shot["rgb_sha256"],
                  shot["arquivo"])
    controls = json.loads((HERE / "controles.json").read_bytes())
    fixed = {(r["variante"], r["edicao"], r["mapa"], r["periodo"]): r for r in controls}
    maps = ("OneIsland_Harbor_Frlg", "NavelRock_1F_Frlg", "TrainerTower_Lobby_Frlg")
    check(len(fixed) == len(controls) == 24, "controles")
    for ed, name, period in product(EDITIONS, maps, ("noite", "dia")):
        before, after = (fixed[v, ed, name, period] for v in ("camera", "camera-luz"))
        check(all(before[s] == after[s] for s in ("tipo", "posicao", "pixels", "paleta4", "save_inicial")), name)
        expected_hours = range(10, 16) if period == "dia" else range(0, 5)
        check(all(row["hora"] in expected_hours for row in (before, after)), (name, period))
    print(f"{len(runs)} percursos, {len(rows)} observações de divisa, {len(shots)} capturas e {len(controls)} controles.")


if __name__ == "__main__":
    verify()
