"""Check new Gen 1–4 builds for changes that invalidate the #234 habitat samples."""

import argparse
from copy import deepcopy
from csv import DictReader
import json
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile

from habitats import HERE, ROOT, EDITIONS, TARGETS, summarize, validate, numbers, path_for
from conferir_234 import BUNDLE, evidence, rolls, walk
from trechos import COAST, LANES, PRIMARY
from habitats import cells, digest, AREA, HABITATS, POOLS
from conferir_costa import ARCHIVE, MANIFEST, verify


def compare(reference, actual):
    validate(actual)
    for mid in TARGETS:
        a = reference["mapas"][str(mid)]
        b = actual["mapas"][str(mid)]
        for key in ("pontos", "metodos", "habitat"):
            assert a[key] == b[key], (numbers(mid), key, "rever captura e AREA")
    assert actual["familias"] == reference["familias"], "rever famílias e fases"


def reject(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError(f"Controle negativo aceito por {fn.__name__}")


def negatives(archive, base):
    # Use only copies of the records. No changes to ROMs or saves.
    for mid, kind in ((29, "agua"), (0x251E, "terra")):
        bad = deepcopy(base)
        bad["mapas"][str(mid)][kind] = 0
        reject(validate, bad)
    bad = deepcopy(base)
    bad["mapas"][str(0x2505)]["terra"] = 1
    reject(validate, bad)
    bad = deepcopy(base)
    bad["mapas"][str(0x2500)]["pontos"][0][2] += 1
    reject(compare, base, bad)
    bad = deepcopy(base)
    bad["familias"]["280"][2].remove(475)
    reject(validate, bad)
    bad = deepcopy(base)
    bad["familias"]["170"][0][0] = 494
    reject(validate, bad)
    fake = json.loads(archive.read("Hard/fases.json"))
    fake["mapas"]["29"]["fases"][0]["1"] = {"171": 48}
    reject(rolls, base, fake, False)
    lane = json.loads(archive.read("Normal/campo/12-terra.json"))
    lane["retorno"].pop()
    reject(walk, lane, LANES["12-terra"], {281, 282, 475})
    bad = deepcopy(base)
    for tile in bad["mapas"]["29"]["amostra"]:
        if tile[:2] == [12, 13]:
            tile[-1] = 0
    reject(validate, bad)
    bad = deepcopy(base)
    bad["mapas"][str(0x2505)]["pontos"].append([239, 0x2505, 76, 39, 0])
    reject(validate, bad)
    print("Dez controles negativos recusados.")


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--candidatas", type=Path, default=ROOT / "roms")
    arg.add_argument(
        "--mesmo-terreno", type=Path, help="Comparar todas as células e conexões com este par de referência"
    )
    a = arg.parse_args()
    assert evidence(HERE) == (HERE / "capturas.tsv").read_text()
    with ZipFile(HERE / BUNDLE) as z:
        base = json.loads(z.read("campanha.json"))
        negatives(z, base)
    # Field evidence belongs only to a matching pair. A newer build still
    # needs a fresh run even if the checked encounter tables stayed the same.
    observed = {ed: digest((a.candidatas / path_for(ed)).read_bytes()) for ed in EDITIONS}
    verified = None
    for label, manifest, archive in (
        ("#248", MANIFEST, ARCHIVE),
        ("Nicolas", ROOT / "mods/hoenn/gen1-4-nicolas/manifest.json", HERE / "costa-nicolas.zip"),
    ):
        hashes = json.loads(manifest.read_bytes())
        if all(observed[ed] == hashes[ed]["rom_sha256"] for ed in EDITIONS):
            verify(archive, a.candidatas, manifest)
            verified = label
            break
    # O lote de encontros substituiu as tabelas. Conferir a nova distribuição
    # por reconstrução exata e usar a anterior para as amostras arquivadas.
    pack = ROOT / "mods/hoenn/gen1-4-encontros"
    hashes = json.loads((pack / "manifest.json").read_bytes())
    # As ilhotas acrescentaram 37 grupos de grama ao #291. Validar a
    # alteração pelas próprias regras e preservar a grade da ROM atual.
    layers = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py"))["LAYERS"]
    later = layers[layers.index(pack.name) + 1:]
    builds = [(pack.parent / p, json.loads((pack.parent / p / "manifest.json").read_bytes()))
              for p in reversed(later)]
    build = run_path(str(pack / "montar.py"))

    def historical(raw, ed):
        candidate = raw
        for folder, manifest in builds:
            if digest(candidate) == manifest[ed]["rom_sha256"]:
                layer = run_path(str(folder / "montar.py"))
                parent = layer["parent"](candidate, ed)
                expected = parent
                if folder.name == "gen1-4-ilhotas-surf":
                    with (folder / "ilhas.tsv").open() as f:
                        keys = {
                            tuple(map(int, row["mapa"].split(".")))
                            for row in DictReader(f, delimiter="\t")
                        }
                    expected = bytearray(parent)
                    run_path(str(folder / "fauna.py"))["fill"](parent, expected, keys)
                elif folder.name == "gen1-4-area-385":
                    expected = layer["patch"](parent)
                    assert candidate == expected, (ed, folder.name)
                for table in (POOLS, HABITATS, AREA):
                    assert candidate[table] == expected[table], (ed, folder.name, table)
                candidate = parent
        if digest(candidate) != hashes[ed]["rom_sha256"]:
            return raw
        before = build["parent"](candidate, ed)
        assert build["prepare"](before, ed) == candidate
        result = bytearray(raw)
        for table in (POOLS, HABITATS, AREA):
            result[table] = before[table]
        print(ed, "encontros conferidos. Amostras antigas com as tabelas anteriores e o terreno atual.")
        return bytes(result)

    for ed in EDITIONS:
        raw = historical((a.candidatas / path_for(ed)).read_bytes(), ed)
        data = summarize(raw)
        if a.mesmo_terreno:
            reference = (a.mesmo_terreno / path_for(ed)).read_bytes()
            reference = historical(reference, ed)
            assert summarize(reference) == data, (ed, "tabelas ou amostras alteradas")
            for mid in PRIMARY:
                assert cells(reference, mid) == cells(raw, mid), (ed, numbers(mid), "terreno ou conexão")
            print(ed, len(PRIMARY), "mapas com terreno e conexões idênticos.")
        compare(base, data)
        for k, previous in base["mapas"].items():
            current = data["mapas"][k]
            if current != previous:
                status = (
                    f"mudou desde o #230. Percurso conferido no par {verified}."
                    if verified and int(k) in COAST
                    else "mudou. Repetir a prova no mGBA."
                )
                print(ed, numbers(int(k)), previous["nome"], status)
        print(
            ed,
            "famílias, habitats e pontos de referência conferidos. A revisão visual permanece separada.",
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    main()
