"""Recompute the native evidence summary. Run with Python and Pillow."""
import csv
import gzip
import hashlib
import io
import json
import struct
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
EDITIONS = ("Normal", "Hard")
FIXED = {"JourneyAtlasCoast02": 1, "JourneyAtlasCoast03": 1, "JourneyAtlasCoast21": 1,
         "JourneyAtlasCoast23": 0, "JourneyAtlasCoast25": 1}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def image(archive, name):
    return Image.open(io.BytesIO(archive.read(name))).convert("RGB")


def load(name):
    return json.loads(gzip.decompress((HERE / name).read_bytes()))


def verify():
    runs = load("travessias.json.gz")
    indexed = {(r["versao"], r["edicao"], r["passagem"]): r for r in runs}
    with (HERE / "divisas.tsv").open() as f:
        records = list(csv.DictReader(f, delimiter="\t"))
    rows = {(r["edicao"], r["origem"], r["destino"]): r for r in records}
    check(len(rows) == len(records) == len(indexed) == len(runs) == 136, "matriz incompleta")
    counts = Counter()

    with zipfile.ZipFile(HERE / "recortes.zip") as crops:
        @lru_cache(None)
        def shape(h):
            im = image(crops, h + ".png")
            check(hashlib.sha256(im.tobytes()).hexdigest() == h, "conteúdo do recorte")
            palette = {}
            indexed = bytes(palette.setdefault(p, len(palette)) for p in struct.iter_unpack("3B", im.tobytes()))
            return hashlib.sha256(indexed).hexdigest()

        for ed in EDITIONS:
            for i in range(34):
                name = f"JourneyAtlasCoast{i:02}"
                before = indexed["antes", ed, name]
                for version in ("antes", "depois"):
                    run = indexed[version, ed, name]
                    points = run["pontos"]
                    check(run["contadores"] == [1, 2] and points["mar"]["posicao"] == points["continue"]["posicao"]
                          and points["origem"]["posicao"] == points["retorno_origem"]["posicao"], "SAVE/Continue")
                    check(len(points) == 8 and len(run["divisas"]) == 2, "observações da rota")
                    for point_name, p in points.items():
                        check(len(p["amostras"]) == 27 and len(p["grade_sha256"]) == 64, "amostragem")
                        for field in ("posicao", "recorte", "grade_sha256"):
                            check(p[field] == before["pontos"][point_name][field], f"{ed} {name} {field}")
                    for j, seam in enumerate(run["divisas"]):
                        keys = seam["observacoes"]
                        hashes = [{h for _, h in points[k]["amostras"]} for k in keys]
                        common = set.intersection(*hashes)
                        shapes = set.intersection(*({shape(h) for h in hs} for hs in hashes))
                        row = rows[ed, points[keys[0]]["posicao"][0], seam["destino"]]
                        check(common == set(seam["fases_iguais"]) and len(common) == int(row["rgb_" + version]), "RGB")
                        check(shapes == set(seam["fases_desenho"]) and len(shapes) == int(row["desenho_" + version]), "desenho")
                        if FIXED.get(name) == j:
                            check(len(common) == (8 if version == "depois" else 0), "cinco divisas")
                        counts[ed, version, "RGB" if common else "cores" if shapes else "desenho"] += 1

    shots = json.loads((HERE / "telas.json").read_text())
    with zipfile.ZipFile(HERE / "telas.zip") as screens:
        check(len(shots) == len(screens.namelist()) == 40, "telas")
        for s in shots:
            im = image(screens, s["tela"]).crop(s["recorte"])
            check(hashlib.sha256(im.tobytes()).hexdigest() == s["recorte_sha256"], s["tela"])

    bumps = load("colisoes.json.gz")
    expected = {(ed, f"JourneyAtlasCoast{i:02}") for ed in EDITIONS for i in range(34)}
    check(len(bumps) == 68 and {(b["edicao"], b["entrada_atlas"]) for b in bumps} == expected, "colisões")
    for b in bumps:
        p = b["capturas"]
        check(b["quadros_contra_recife"] == 60 and b["intervalo_de_leitura"] == 4, "leitura da colisão")
        check(p["inicio"]["posicao"] == p["bloqueio"]["posicao"] == p["volta"]["posicao"] == b["origem"]
              and p["agua"]["posicao"] == b["agua_livre"] != b["origem"], "posição após colisão")
    for ed in EDITIONS:
        for version in ("antes", "depois"):
            print(ed, version, *(f"{k}={counts[ed, version, k]}" for k in ("RGB", "cores", "desenho")))


if __name__ == "__main__":
    verify()
