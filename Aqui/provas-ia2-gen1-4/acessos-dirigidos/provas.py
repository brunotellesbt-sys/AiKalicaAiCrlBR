"""Empacota ou confere os percursos e os saves sem precisar de um emulador."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import struct
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "rodada-144"
sys.path.insert(0, str(OLD))
from verificar import check, validate_save

VERSIONS = ("publica", "candidata", "corrigida", "loja", "rivais", "rodada-144")
ISLAND = "MAP_FOUR_ISLAND"
EDITIONS = ("Normal", "Hard")


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def digest(data):
    return sha256(data).hexdigest()


def cases_for(version, cases, roster):
    if version == "rodada-144":
        return roster
    if version in ("loja", "rivais"):
        return {k: r for k, r in cases.items() if r["map_id"] == ISLAND}
    return cases


def parents(edition):
    patch = ROOT / "mods/hoenn/gen1-4-four-island"
    hashes = read(patch / "validation.json")[edition]
    coast = read(ROOT / "mods/hoenn/atlas-reef-seams/validation.json")["campaign"][edition]
    check(hashes["parent_sha256"] == coast["sha256"], edition)
    check(digest((patch / (edition + ".bps")).read_bytes()) == hashes["patch_sha256"], edition)
    shop = read(ROOT / "mods/hoenn/gen1-4-dewford-training/validation.json")[edition]["coast_169"]
    rivals = read(ROOT / "mods/hoenn/gen1-4-third-rival/validation.json")["editions"][edition]
    check(
        hashes["loja"]["parent_sha256"] == shop["rom_sha256"]
        and hashes["rivais"]["parent_sha256"] == rivals["output_sha256"],
        edition,
    )
    return dict(
        publica=coast["parent"],
        candidata=coast["sha256"],
        corrigida=hashes["rom_sha256"],
        loja=hashes["loja"]["rom_sha256"],
        rivais=hashes["rivais"]["rom_sha256"],
        **{"rodada-144": hashes["rom_sha256"]},
    )


def prove_case(name, version, r, case):
    check(r["versao"] == version, name)
    island = case["map_id"] == ISLAND
    if island:
        check(r["variavel_da_cena"] == [0x4186, 0, 1] and r["confirmacoes_da_cena"] > 0, name)
        check(r["primeira_casa"] == ([25, 15] if name == "four-island-terra" else [0, 35]), name)
    if name == ISLAND and version in ("publica", "candidata"):
        check(
            r["estado"] == "devolvido ao mar pela cena"
            and r["apos_cena"] == case["origem"]
            and r["posicao_apos_cena"] == case["partida"],
            name,
        )
        return False
    if name == ISLAND:
        check(r["revisita_sem_cena"] == [0, 35], name)
    if name == "MAP_BATTLE_FRONTIER_RECEPTION_GATE":
        check(r["variavel_da_cena"] == [0x40D0, 0, 1] and r["confirmacoes_da_cena"] > 0, name)
    check(r["estado"] == "ida, Continue e volta" and r["retorno"] == case["retorno"], name)
    check(
        r["depois_continue"] == case["chegada"] and r["surf_depois_continue"] == case["surf_na_chegada"],
        name,
    )
    return True


def pack(folder, archive, edition, cases, roster):
    with ZipFile(archive, "w") as z:
        for version in VERSIONS:
            directory = folder / version / edition
            expected = cases_for(version, cases, roster)
            check({f.stem for f in directory.glob("*.json")} == expected.keys(), str(directory))
            for name in sorted(expected):
                prefix = directory / name
                files = [prefix.with_suffix(".json")]
                if version != "rodada-144":
                    files.append(prefix.with_suffix(".png"))
                if "save_sha256" in read(files[0]):
                    files.append(prefix.with_suffix(".sav"))
                for f in files:
                    member = ZipInfo(version + "/" + f.name, (2026, 12, 11, 0, 0, 0))
                    z.writestr(member, f.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)


def audit(archive, edition, cases, roster):
    hashes = parents(edition)
    counts = {"zip_sha256": digest(archive.read_bytes())}
    confirmed = {}
    members = set()
    seeds = {}
    with ZipFile(archive) as z:
        for version in VERSIONS:
            group = cases_for(version, cases, roster)
            ids = set()
            saves = 0
            for name, case in group.items():
                prefix = version + "/" + name
                members.add(prefix + ".json")
                r = json.loads(z.read(prefix + ".json"))
                key = case["map_id"]
                check(
                    (r["edicao"], r["map_id"], r["rom_sha256"]) == (edition, key, hashes[version]), prefix
                )
                progress = r["progresso"]
                if version == "rodada-144":
                    origin = "Kanto" if edition == "Normal" else "Hoenn"
                    seed = (
                        "Aqui/ia6-kanto/saves/normal-insignia-de-brock.sav"
                        if origin == "Kanto"
                        else "Aqui/provas-ia2-gen1-4/Rustboro-Stone-Hard.sav"
                    )
                    masks = [0, 1, 0] if origin == "Kanto" else [1, 0, 0]
                    check(
                        r["origem"] == origin
                        and r["estado"] in ("ida, volta e Continue", "sem percurso confirmado"),
                        prefix,
                    )
                    saved = r["estado"] == "ida, volta e Continue"
                    if saved:
                        check(
                            r["percurso"]["retorno"] == r["depois_continue"] and r["tentativas"] > 0, prefix
                        )
                else:
                    seed = (
                        "Aqui/ia6-kanto/saves/normal-rota4-apos-eren.sav"
                        if name == "rota4-apos-eren"
                        else f"Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav"
                    )
                    masks = [0, 1, 0] if name == "rota4-apos-eren" else [255, 255, 255]
                    saved = prove_case(name, version, r, case)
                    members.add(prefix + ".png")
                    png = z.read(prefix + ".png")
                    check(
                        png[:8] == b"\x89PNG\r\n\x1a\n"
                        and struct.unpack_from(">II", png, 16) == (240, 160),
                        prefix,
                    )
                if seed not in seeds:
                    seeds[seed] = digest((ROOT / seed).read_bytes())
                check((r["bateria"], r["bateria_sha256"]) == (seed, seeds[seed]), prefix)
                check(progress["texto"] == 2 and progress["insignias"] == masks, prefix)
                check(("save_sha256" in r) == saved, prefix)
                if saved:
                    row = roster[key]
                    check(r["grupo_numero"] == [int(row["grupo"]), int(row["numero"])], prefix)
                    members.add(prefix + ".sav")
                    validate_save(z.read(prefix + ".sav"), r)
                    saves += 1
                    if key == name:
                        ids.add(key)
            counts[version] = dict(relatorios=len(group), saves=saves, ids=len(ids))
            confirmed[version] = ids
        check(len(members) == len(z.namelist()) and members == set(z.namelist()), edition)
    return counts, confirmed


def matrix_text(roster, ids):
    buf = StringIO()
    fields = ("map_id", "mapa", "publica", "corrigida", "proxima_verificacao")
    writer = csv.DictWriter(buf, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for key, r in roster.items():
        public = "acesso pendente"
        if key in ids["publica"]:
            public = "percurso dirigido"
        elif key == ISLAND:
            public = "cena devolve ao mar"
        elif r["Normal"] == r["Hard"] == "ida, volta e Continue":
            public = "percurso da rodada de 144"
        fixed = "acesso pendente"
        if key in ids["corrigida"]:
            fixed = "percurso dirigido"
        elif key in ids["rodada-144"]:
            fixed = "percurso da rodada de 144"
        writer.writerow(
            dict(
                map_id=key,
                mapa=r["mapa"],
                publica=public,
                corrigida=fixed,
                proxima_verificacao=r["proxima_verificacao"] if fixed == "acesso pendente" else "—",
            )
        )
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--empacotar", type=Path, metavar="PASTA_DE_RESULTADOS")
    directory = parser.parse_args().empacotar
    batch = rows(OLD / "mapas.tsv")
    roster = {r["map_id"]: r for r in batch}
    check(len(roster) == len(batch) == 144, "Lote anterior")
    all_cases = read(HERE / "percursos.json")
    cases = {r.get("controle", r["map_id"]): r for r in all_cases}
    check(len(cases) == len(all_cases) and all(r["map_id"] in roster for r in all_cases), "Percursos")
    manifests = {}
    ids = {}
    for edition in EDITIONS:
        archive = HERE / (edition + ".zip")
        if directory:
            pack(directory, archive, edition, cases, roster)
        manifests[edition], ids[edition] = audit(archive, edition, cases, roster)
        print(edition, len(ids[edition]["rodada-144"] | ids[edition]["corrigida"]), "de 144 na corrigida")
    check(ids["Normal"] == ids["Hard"], "Cobertura entre edições")
    matrix = matrix_text(roster, ids["Normal"])
    manifest = HERE / "manifesto.json"
    matrix_file = HERE / "matriz.tsv"
    if directory:
        manifest.write_text(json.dumps(manifests, indent=2) + "\n")
        matrix_file.write_text(matrix)
    else:
        check(
            manifests == read(manifest) and matrix == matrix_file.read_text(),
            "Matriz ou manifesto divergente",
        )


if __name__ == "__main__":
    main()
