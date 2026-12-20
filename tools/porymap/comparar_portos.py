"""Reproduzir a série histórica em memória com um checkout completo, sem abrir o jogo."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from migrar import ROOT, common, pair
from revisar_tiles import analyze, load_comparison, read_map, save_report

# Ordem das integrações. O #317 partiu das ROMs do #318.
LAYERS = {
    321: "water-path-original",
    324: "surf-ilha2",
    323: "agua-ilha5",
    322: "porto-ilha",
    320: "ilha5",
    317: "acabamento-portos",
    318: "dialogos-ingles",
    316: "divisas-mar",
    315: "mart-pallet",
    314: "trava-celadon",
}


@dataclass(frozen=True)
class Case:
    name: str
    before: int
    after: int
    key: tuple
    rect: tuple
    rule: str = ""
    points: tuple = ()
    camera: tuple = None
    via: tuple = None
    lanes: tuple = ()


CASES = (
    Case("trilha", 324, 321, (37, 56), (5, 75, 12, 80)),
    Case("loja", 314, 315, (37, 0), (1, 17, 7, 23)),
    Case(
        "orla", 315, 316, (37, 52), (0, 32, 2, 38), "orla", ((0, 35), (0, 36), (0, 37))
    ),
    Case(
        "canal",
        315,
        316,
        (91, 64),
        (6, 26, 27, 28),
        "prolongamento",
        tuple((x, 28) for x in (*range(6, 13), *range(21, 28))),
        (91, 99),
    ),
    Case("fachada", 318, 317, (37, 17), (16, 12, 23, 18), "rodape", ((23, 18),)),
    Case("ponte", 317, 320, (37, 5), (30, 28, 37, 33), "ponte", ((33, 31), (34, 31))),
    Case("barco", 317, 320, (37, 16), (0, 13, 7, 19), "barco", ((4, 18),), (92, 90)),
    Case(
        "porto",
        320,
        322,
        (37, 16),
        (17, 13, 23, 19),
        "banco",
        tuple((x, y) for y in range(13, 19) for x in range(17, 21)) + ((20, 19),),
        (37, 52),
    ),
    Case("pedra", 320, 322, (37, 52), (0, 13, 3, 18), "pedra", ((1, 14), (1, 15))),
    Case(
        "saida",
        320,
        322,
        (37, 52),
        (0, 18, 3, 28),
        "saida",
        tuple((0, y) for y in (21, 22, 24, 27, 28)),
        lanes=((0, 18, 0, 28),),
    ),
    Case(
        "agua",
        322,
        323,
        (37, 16),
        (0, 16, 4, 19),
        "paleta",
        tuple((0, y) for y in range(16, 20)),
        (93, 0),
        (92, 90),
    ),
    Case(
        "ilha2",
        323,
        324,
        (37, 13),
        (10, 5, 18, 16),
        "desembarque",
        ((12, 7), (13, 7), *((14, y) for y in range(7, 15)), (15, 14)),
    ),
)


def diagnose(games, case):
    rim = ctx = None
    if case.camera:
        grid, art, info, changes, ctx = load_comparison(
            games, case.key, case.camera, case.via
        )
    else:
        grid, art, info, changes, rim = read_map(
            games, case.key, None, case.rule == "orla"
        )
    return analyze(grid, art, case.rect, info, changes, [], case.lanes, ctx, rim), art


def history(roms):
    # Os patches reversos e os hashes são os dos PRs, inclusive em clones rasos.
    root = ROOT / "mods/hoenn"
    transform = run_path(str(root / "gen1-4-sem-bases/montar.py"))["transform"]
    # Desfazer em memória apenas as etapas posteriores à série, caso a main avance.
    registry = run_path(str(ROOT / "tools/hoenn/gen1_4_downloads.py"))["LAYERS"]
    base = "gen1-4-water-path-original"
    for layer in reversed(registry[registry.index(base) + 1 :]):
        roms = {
            ed: transform(data, ed, True, root / layer) for ed, data in roms.items()
        }
    for number, layer in LAYERS.items():
        yield number, common(roms)
        if number != 314:
            folder = root / ("gen1-4-" + layer)
            roms = {ed: transform(data, ed, True, folder) for ed, data in roms.items()}


def compare(roms, output):
    reports = {}
    with TemporaryDirectory() as tmp:
        for number, games in history(roms):
            for case in CASES:
                if number not in (case.before, case.after):
                    continue
                name = f"{case.name}-{number}"
                report, art = diagnose(games, case)
                expected = (
                    {case.rule: set(case.points)}
                    if case.rule and number == case.before
                    else {}
                )
                seen = {
                    alert["regra"]: set(alert["casas"]) for alert in report["alertas"]
                }
                if expected != seen:
                    raise ValueError(
                        f"{name} deveria indicar {expected}, obteve {seen}"
                    )
                save_report(Path(tmp) / name, report, art)
                reports[name] = {
                    k: report[k]
                    for k in (
                        "edicoes",
                        "mapa",
                        "area",
                        "alertas",
                        "limites",
                        "camera",
                        "borda",
                        "faixas",
                    )
                    if k in report
                }
                print(name, {rule: len(points) for rule, points in seen.items()})
        with ZipFile(output, "x") as bundle:
            for name in sorted(reports):
                bundle.writestr(
                    ZipInfo(name + ".html"),
                    (Path(tmp) / name / "index.html").read_bytes(),
                    compress_type=ZIP_DEFLATED,
                )
            bundle.writestr(
                ZipInfo("resultados.json"),
                json.dumps(reports, ensure_ascii=False, indent=2),
                compress_type=ZIP_DEFLATED,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--roms",
        type=Path,
        default=ROOT / "roms",
        help="Par atual da Gen 1–4 com SHA256SUMS",
    )
    parser.add_argument("--saida", type=Path, required=True, help="Novo arquivo ZIP")
    args = parser.parse_args()
    compare(pair(args.roms), args.saida)
