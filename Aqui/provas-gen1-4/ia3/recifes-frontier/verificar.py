"""Conferir as capturas, as travessias, as colisões e o Continue na Frontier."""
import csv
import gzip
import hashlib
import io
import json
import struct
from itertools import product
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
REEFS = {2: 1, 3: 1, 21: 1, 23: 0, 25: 1}
HARBORS = {1, 11}
EDITIONS = ("Normal", "Hard")
STAGES = (("origem", "entrada", "retorno_entrada", "retorno_origem"),
          ("saida", "mar", "continue", "retorno_saida"))


def check(condition, label):
    if not condition:
        raise ValueError(str(label))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compressed(name):
    return json.loads(gzip.decompress((HERE / name).read_bytes()))


def rgb(archive, name):
    return Image.open(io.BytesIO(archive.read(name))).convert("RGB")


def verify():
    records = compressed("percursos.json.gz")
    runs = {(r["edicao"], r["periodo"], r["passagem"], r["versao"]): r for r in records}
    with (HERE / "divisas.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    table = {(r["edicao"], r["periodo"], r["passagem"], r["destino"]): r for r in rows}
    check(len(records) == len(runs) == len(rows) == len(table) == 164, "matriz principal")

    shapes = {}
    with ZipFile(HERE / "recortes.zip") as crops:
        for file in crops.namelist():
            raw = rgb(crops, file).tobytes()
            check(digest(raw) + ".png" == file, file)
            colors = {}
            shapes[file[:-4]] = bytes(colors.setdefault(c, len(colors)) for c in struct.iter_unpack("3B", raw))

    for ed, period in product(EDITIONS, ("dia", "noite")):
        for i in (sorted(HARBORS | REEFS.keys()) if period == "dia" else range(34)):
            passage = f"JourneyAtlasCoast{i:02}"
            base = runs[ed, period, passage, "base"]
            for ver, label in (("base", "antes"), ("final", "depois")):
                key = (ed, period, passage, ver)
                r = runs[key]
                ps = r["pontos"]
                check(r["contadores"] == [1, 2] and len(ps) == 8 and len(r["divisas"]) == 2, key)
                check(ps["mar"]["posicao"] == ps["continue"]["posicao"]
                      and ps["origem"]["posicao"] == ps["retorno_origem"]["posicao"], (key, "Continue"))
                for tag, p in ps.items():
                    old = base["pontos"][tag]
                    check(all(p[k] == old[k] for k in ("grade_sha256", "posicao", "recorte", "tipo", "clima")), (key, tag))
                    if i not in HARBORS and i not in REEFS:
                        check(p["hashes"] == old["hashes"], (key, tag, "controle visual"))
                    h = p["hora"][0]
                    check(p["fast_forward"] and (10 <= h < 16 if period == "dia" else h < 5 or h >= 21), (key, h))
                    check(len(p["fases"]) == 27 and len(p["hashes"]) == 8 and set(p["fases"]) == set(range(8))
                          and set(p["hashes"]) <= shapes.keys(), (key, tag, "amostras"))
                for j, seam in enumerate(r["divisas"]):
                    tags = STAGES[j]
                    check(list(tags) == seam["observacoes"], key)
                    phases = [set(ps[tag]["hashes"]) for tag in tags]
                    same = set.intersection(*phases)
                    patterns = set.intersection(*({shapes[v] for v in hs} for hs in phases))
                    expected = "RGB"
                    if ver == "base" and REEFS.get(i) == j:
                        expected = "desenho"
                    elif ver == "base" and period == "noite" and i in HARBORS:
                        expected = "cor"
                    status = "RGB" if same else "cor" if patterns else "desenho"
                    row = table[ed, period, passage, seam["destino"]]
                    check(status == expected == row[label] and len(same) == (8 if expected == "RGB" else 0)
                          and same == set(seam["fases_iguais"]), (key, j))
                    check(len(same) == int(row["fases_rgb_" + label])
                          and len(patterns) == int(row["fases_desenho_" + label])
                          and row["origem"] == ps[tags[0]]["posicao"][0]
                          and [int(row["x"]), int(row["y"])] == seam["canto_no_destino"], (key, j, "tabela"))

    impacts = compressed("colisoes.json.gz")
    check(len(impacts) == 68 and {(r["edicao"],r["entrada_atlas"]) for r in impacts}
          == set(product(EDITIONS, (f"JourneyAtlasCoast{i:02}" for i in range(34)))), "matriz das colisões")
    for r in impacts:
        p = r["capturas"]
        check(r["quadros_contra_recife"] == 60 and r["intervalo_de_leitura"] == 4
              and p["bloqueio"]["posicao"] == p["inicio"]["posicao"] == p["volta"]["posicao"] == r["origem"]
              and p["agua"]["posicao"] == r["agua_livre"] != r["origem"], r["entrada_atlas"])

    catalog = compressed("indice-telas.json.gz")
    arrivals = json.loads((HERE / "frontier.json").read_bytes())
    builds = json.loads((REPO / "mods/hoenn/coastal-frontier/validation.json").read_bytes())["editions"]
    arrival = {(r["edicao"], r["caso"], r["versao"]): r for r in arrivals}
    check(len(arrivals) == len(arrival) == 8 and len({r["arquivo"] for r in catalog}) == len(catalog) == 72, "telas")
    with ZipFile(HERE / "telas.zip") as screens:
        check(len(screens.namelist()) == 88, "arquivos PNG")
        for s in catalog:
            k = (s["edicao"], "noite", s["rota"], s["versao"])
            p = runs[k]["pontos"][s["parada"]]
            delta = s["quadro"] - p["quadro"]
            check(0 <= delta <= 182 and delta % 7 == 0 and p["hashes"][p["fases"][delta // 7]] == s["pixels"]
                  and s["recorte"] == p["recorte"], s["arquivo"])
            im = rgb(screens, s["arquivo"])
            check(im.size == (240,160) and digest(im.crop(s["recorte"]).tobytes()) == s["pixels"], s["arquivo"])
        for ed, case in product(EDITIONS, ("18", "regular")):
            old, new = (arrival[ed, case, v] for v in ("base", "final"))
            check(all(old[k] == new[k] for k in ("origem_sha256", "posicao", "contadores", "equipe_inicial_sha256",
                                                "equipe_sha256", "mudancas_equipe")), (ed, case))
            with ZipFile(REPO / "mods/hoenn/frontier-dex-habitats" / (ed + ".zip")) as original:
                check(digest(original.read(old["arquivo"])) == old["origem_sha256"], (ed, case, "save do PR #143"))
            for r in (old, new):
                version = r["versao"]
                key = "parent_sha256" if version == "base" else "rom_sha256"
                check(r["rom_sha256"] == builds[ed][key] and r["posicao"] == ["BattleFrontier_OutsideWest",20,71]
                      and r["contadores"][1] == r["contadores"][0] + 1, (ed, case, version))
                for stage in ("chegada", "continue"):
                    name = f"Frontier/{version}/{ed}/{case}-{stage}.png"
                    check(digest(rgb(screens, name).tobytes()) == r["tela_" + stage], name)
    print("164 percursos, 656 pares de grades, 68 colisões, 8 ensaios na Frontier e 88 telas conferidos.")


if __name__ == "__main__":
    verify()
