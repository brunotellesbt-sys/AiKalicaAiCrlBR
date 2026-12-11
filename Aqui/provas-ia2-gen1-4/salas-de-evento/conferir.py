"""Confere a matriz cumulativa, as capturas e cada bateria sem precisar da ROM."""

from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from jogar import CATEGORIES, HERE, ROOT, expected_rom
from verificar import check, digest, rows, validate_save, sections

STAGES = {
    category: {"inscricao": (13, 4), "entrada": (25, n), "competicao": (25, n), "volta": (13, 4)}
    for category, n in CATEGORIES.items()
}
STAGES.update(
    PWT={"inscricao": (84, 0), "rodada": (84, 1), "volta": (84, 0)},
    PALACE={
        "inscricao": (26, 22),
        "corredor": (26, 23),
        "sala": (26, 24),
        "batalha": (26, 24),
        "volta": (26, 22),
    },
    LIGA={"wallace": (16, 4), "batalha": (16, 4), "hall": (16, 11), "continue": (1, 1)},
)


def verify_structure(r):
    check(r["mapas_lidos"] == 2047, "censo")
    for key in ("MAP_CONTEST_HALL", "MAP_ROUTE104_PROTOTYPE"):
        check(
            all(
                r[key][field] == 0
                for field in (
                    "portas_recebidas",
                    "portas_de_saida",
                    "conexoes_recebidas",
                    "conexoes_de_saida",
                )
            ),
            key,
        )
    route = r["MAP_ROUTE104_PROTOTYPE"]
    check(
        route["dimensoes"] == [1, 1]
        and route["celulas_sem_colisao"] == 1
        and route["contagens_de_eventos"] == [0] * 4
        and not route["scripts_de_mapa"],
        "protótipo",
    )
    branches = r["MAP_CONTEST_HALL"]["destinos_do_balcao"]
    check(
        [(b["categoria"], b["grupo_numero"]) for b in branches]
        == [(c, [25, n]) for c, n in CATEGORIES.items()],
        "destinos de Lilycove",
    )


def battery_flag(raw, flag):
    slots = [sections(raw, i) for i in range(2)]
    slot = max(slots, key=lambda s: int.from_bytes(raw[s[0] + 4092 : s[0] + 4096], "little"))
    from recover_ia6_avatar_saves import PAYLOAD

    offset = 0x1E30 + flag // 8
    return bool(raw[slot[1 + offset // PAYLOAD] + offset % PAYLOAD] & (1 << (flag % 8)))


def verify_edition(ed, matrix):
    checksums = {p: h for h, p in (line.split() for line in (HERE / "SHA256SUMS").read_text().splitlines())}
    archive = HERE / (ed + ".zip")
    check(digest(archive.read_bytes()) == checksums[archive.name], ed)
    with ZipFile(archive) as z:
        paths = set()
        for version in ("publica", "corrigida"):

            def read(name):
                path = f"{version}/{name}"
                paths.add(path)
                return z.read(path)

            rom = expected_rom(ed, version)
            structure = json.loads(read("estrutura.json"))
            check(
                (structure["edicao"], structure["versao"], structure["rom_sha256"]) == (ed, version, rom),
                ed,
            )
            verify_structure(structure)
            for case, stages in STAGES.items():
                r = json.loads(read(f"{case}/resultado.json"))
                check(
                    (r["edicao"], r["versao"], r["rom_sha256"], r["cenario"]) == (ed, version, rom, case),
                    case,
                )
                check(set(r["mapas"]) == {i for i, row in matrix.items() if row["prova"] == case}, case)
                seed = (ROOT / r["bateria"]).read_bytes()
                check(digest(seed) == r["bateria_sha256"], case)
                points = r["pontos"]
                check([p["arquivo"] for p in points] == [s + ".png" for s in stages], case)
                prev = 0
                for p, loc in zip(points, stages.values(), strict=True):
                    check(p["grupo_numero"] == list(loc) and prev < p["entrada"] <= len(r["entradas"]), p)
                    prev = p["entrada"]
                    with Image.open(BytesIO(read(f"{case}/{p['arquivo']}"))) as img:
                        check(
                            img.format == "PNG"
                            and img.size == (240, 160)
                            and len(img.convert("RGB").getcolors(65536)) >= 10,
                            p,
                        )
                save = r["save"]
                raw = read(f"{case}/{save['arquivo']}")
                if case == "LIGA":
                    check(
                        not battery_flag(seed, 0xB5A)
                        and battery_flag(raw, 0xB5A)
                        and r["titulo_apos_continue"],
                        case,
                    )
                    check(
                        r["equipe_reforcada"] and r["retorno_continue"] == points[-1]["grupo_numero"], case
                    )
                    check(save["grupo_numero"] == [16, 11] and save["coordenada_gravada"] == [7, 5], case)
                    save = dict(save, depois_continue=save["coordenada_gravada"])
                else:
                    check(
                        save["grupo_numero"] == points[-1]["grupo_numero"]
                        and save["depois_continue"] == points[-1]["xy"],
                        case,
                    )
                    if case == "PWT":
                        check(
                            r["adversario_partida"] == [17, 6]
                            and r["adversario_chegada"] == [13, 6]
                            and points[1]["xy"] == [9, 6],
                            case,
                        )
                    elif case == "PALACE":
                        check(r["desfecho_batalha"] == 9, case)
                    else:
                        check(battery_flag(raw, 0x155), case)
                validate_save(raw, save)
        check(len(z.namelist()) == len(paths) and set(z.namelist()) == paths, ed)


def main():
    matrix = {row["map_id"]: row for row in rows(HERE / "matriz.tsv")}
    previous = rows(HERE.parent / "acessos-dirigidos/matriz.tsv")
    check(len(previous) == len(matrix) == 144, "matriz")
    for row in previous:
        current = matrix[row["map_id"]]
        check(current["mapa"] == row["mapa"], current)
        if row["corrigida"] != "acesso pendente":
            check(
                all(current[v] == row[v] for v in ("publica", "corrigida")) and current["prova"] == "rodada anterior",
                current,
            )
    for version in ("publica", "corrigida"):
        totals = Counter(row[version] for row in matrix.values())
        check(
            totals["percurso por evento"] == 10
            and totals["base dos cinco concursos"] == totals["protótipo isolado"] == 1,
            version,
        )
        check(
            sum(n for name, n in totals.items() if name.startswith("percurso"))
            == (141 if version == "publica" else 142),
            version,
        )
    for ed in ("Normal", "Hard"):
        verify_edition(ed, matrix)
        print(f"{ed} · 16 sessões, 16 baterias e 64 capturas verificadas")


if __name__ == "__main__":
    main()
