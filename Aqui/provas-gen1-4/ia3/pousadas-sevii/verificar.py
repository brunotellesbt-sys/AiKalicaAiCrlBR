"""Confere as rotas e capturas de Sevii. Com --rom também lê as portas da candidata."""
import argparse
import csv
import gzip
from io import BytesIO
from itertools import product
import json
from pathlib import Path
import struct
from zipfile import ZipFile

from PIL import Image

from preparar_save import HERE, ISLANDS, SEEDS, digest, prepare

REPO = HERE.parents[3]
LAYERS = REPO / "mods/hoenn"


def check(test, description):
    if not test:
        raise ValueError(str(description))


def tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def verify_rom(path, group_sizes, doors, editions):
    data = path.read_bytes()
    check(digest(data) in {r["rom_sha256"] for r in editions.values()}, path)

    def pointer(offset):
        value = struct.unpack_from("<I", data, offset)[0] - 0x08000000
        check(0 <= value < len(data), (path, hex(offset)))
        return value

    warps = {}
    for group, count in enumerate(group_sizes):
        entries = pointer(0x1516b80 + group * 4)
        for number in range(count):
            header = pointer(entries + number * 4)
            exits = []
            if data[header + 4:header + 8] != bytes(4):
                events = pointer(header + 4)
                if data[events + 1]:
                    table = pointer(events + 8)
                    for index in range(data[events + 1]):
                        x, y, _, target, n, g = struct.unpack_from("<hhBBBB", data, table + 8 * index)
                        exits.append(((x, y), (g, n), target))
            warps[group, number] = exits

    check(len(warps) == 2047, "censo dos mapas")
    inbound = {target for exits in warps.values() for _, target, _ in exits}
    for d in doors:
        lodge, coast, terminal = (tuple(d[key]) for key in ("id_pousada", "id_exterior", "id_terminal"))
        check(lodge not in inbound, ("entrada fixa na pousada", lodge))
        check(warps[lodge] == [((4, 7), coast, d["indice_exterior"])], lodge)
        check(warps[coast][d["indice_exterior"]] == (tuple(d["porta"]), terminal, d["indice_terminal"]), coast)
        check(warps[terminal][d["indice_terminal"]][1:] == (coast, d["indice_exterior"]), terminal)
    print(f"{path.name} — 2.047 mapas e sete portas conferidos")


def main(paths):
    evidence = json.loads(gzip.decompress((HERE / "percursos.json.gz").read_bytes()))
    doors = {d["ilha"]: d for d in evidence["portas"]}
    layers = [json.loads((LAYERS / name / "validation.json").read_bytes())["editions"]
              for name in ("frontier-dex-habitats", "coastal-frontier")]
    routes = tsv(HERE / "rotas.tsv")
    table = {(r["edicao"], r["ilha"]): r for r in routes}
    cases = {(c["edicao"], c["ilha"]): c for c in evidence["casos"]}
    check(set(table) == set(cases) == set(product(SEEDS, ISLANDS)), "sete ilhas em duas edições")
    check(len(routes) == len(evidence["casos"]) == 14 and set(doors) == set(ISLANDS), "linhas duplicadas")
    queue = {r["mapa"] for r in tsv(HERE.parent / "triagem.tsv")
             if r["prova_em_jogo_normal_e_hard"] == "pousadas-sevii/rotas.tsv"}
    check(queue == {d["pousada"] for d in doors.values()}, "sete entradas da fila")
    captures = set()
    with ZipFile(HERE / "telas.zip") as archive:
        for (ed, island), c in cases.items():
            key = ed, island
            old, new = c["preparacao"], c["percurso"]
            d, row = doors[island], table[key]
            check(all((r["edicao"], r["ilha"]) == key for r in (old, new)), key)
            check(old["seed_sha256"] == SEEDS[ed] and digest(prepare(ed, island)) == c["save_preparado_sha256"], key)
            for record, layer, counters in zip((old, new), layers, ([37, 38], [38, 39])):
                check(record["rom_sha256"] == layer[ed]["rom_sha256"], key)
                check(record["contadores"] == counters and record["texto"] == 2, key)
            check(old["save_pousada_sha256"] == new["save_pousada_sha256"] != new["save_cais_sha256"], key)
            p = dict(new["pontos"], pousada=old["pousada"])
            x, y = d["porta"]
            y += 1
            free_x = x - int(island == "Four")
            expected = {
                "pousada": (d["pousada"], [4, 6]), "continue_pousada": (d["pousada"], [4, 6]),
                "fora": (d["exterior"], [x, y]), "livre": (d["exterior"], [free_x, y]),
                "passo": (d["exterior"], [free_x - 1, y]), "terminal": (d["terminal"], [11, 14]),
                "volta": (d["exterior"], [x, y]), "continue_cais": (d["exterior"], [x, y]),
                "controle": (d["exterior"], [x - 1, y]),
            }
            for stage, position in expected.items():
                check((p[stage]["mapa"], p[stage]["xy"]) == position, (key, stage))
            for field in ("pousada", "exterior", "terminal"):
                check(d[field] == row[field], (key, field))
            columns = {"chegada": "fora", "apos_dialogo": "livre", "passo": "passo", "entrada_terminal": "terminal",
                       "retorno": "volta", "continue_cais": "continue_cais", "passo_apos_continue": "controle"}
            for column, stage in columns.items():
                check(row[column] == ",".join(map(str, p[stage]["xy"])), (key, column))
            pages = new["dialogos"]
            check(len(pages) == int(row["paginas_de_dialogo"]) == (10 if island == "Four" else 0), key)
            p.update({f"dialogo-{i}": page for i, page in enumerate(pages, 1)})
            check(all(point["ff"] for point in p.values()), (key, "fast-forward"))
            hashes = {stage: point["rgb_sha256"] for stage, point in p.items()}
            hashes["opcao"] = old["opcao_rgb"]
            for stage, rgb in hashes.items():
                name = f"{ed}/{island}/{stage}.png"
                with Image.open(BytesIO(archive.read(name))) as im:
                    check(im.size == (240, 160) and digest(im.convert("RGB").tobytes()) == rgb, name)
                captures.add(name)
            for controls in [old["controles"], *new["controles"]]:
                frame = 0
                for start, length, button in controls:
                    check(start == frame and length > 0 and button in (0, 1, 8, 16, 32, 64, 128, 256), key)
                    frame += length
        check(len(archive.namelist()) == len(captures) == 160 and set(archive.namelist()) == captures, "arquivo de telas")
    speeds = json.loads((HERE / "velocidade.json").read_bytes())
    for ed in SEEDS:
        pair = sorted((r for r in speeds if r["edicao"] == ed), key=lambda r: r["velocidade"])
        one = cases[ed, "One"]["percurso"]
        check([r["velocidade"] for r in pair] == [1, 4], ("velocidades", ed))
        for r in pair:
            check(r["save_sha256"] == one["save_pousada_sha256"] and r["quadros"] == 469, ed)
            check(r["de"] == [doors["One"]["pousada"], 4, 6] and r["ate"] == [doors["One"]["exterior"], 24, 6], ed)
        check(0 < pair[1]["segundos"] < pair[0]["segundos"], ("tempo", ed))
    print("14 percursos, 28 gravações pelo menu e 160 capturas conferidos")
    for path in paths:
        verify_rom(path, evidence["mapas_por_grupo"], doors.values(), layers[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, action="append", default=[])
    main(parser.parse_args().rom)
