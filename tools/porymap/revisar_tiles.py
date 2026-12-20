"""Conferir um trecho em edição ou cadastrar um exemplo de erro de terreno."""

import argparse
import base64
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from bancos import write_banks
import divisas_tiles as coast
from mapa import ROOT, edits, pointer
from migrar import EDITS, common, equivalent, pair, same
from padroes import RULES, Grid, check, example, matches
from PIL import Image


def digest(data):
    return sha256(data).hexdigest()


def read_project(read, desc, banks, name, context=None):
    """Aceitar só um mapa do mesmo projeto. Não aplicar o banco da ROM a arte editada."""
    (layout,) = [
        d
        for d in json.loads(read("data/layouts/layouts.json"))["layouts"]
        if d["id"] == desc["id"]
    ]
    if any(layout.get(k) != v for k, v in desc.items()):
        raise ValueError("O layout, banco ou tamanho do projeto mudou")
    if json.loads(read(f"data/maps/{name}/map.json"))["layout"] != desc["id"]:
        raise ValueError("O mapa do projeto aponta para outro layout")
    if context is not None:
        expected, border = context
        row = json.loads(read(f"data/maps/{name}/map.json"))
        for key in ("connections", "object_events"):
            if row.get(key) != expected.get(key):
                raise ValueError(
                    f"{name} diverge das ROMs em {key}. Monte o par antes de comparar câmeras"
                )
        if read(desc["border_filepath"]) != border:
            raise ValueError(f"Borda divergente em {name}")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_banks(root, banks)
        for p in (root / "data/tilesets").rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            given = read(rel)
            if not equivalent(rel, given, p.read_bytes()):
                raise ValueError(f"Banco do projeto divergente em {rel}")
    return read(desc["blockdata_filepath"])


def project_grid(path, desc, banks, name, context=None):
    if path.is_dir():
        return read_project(
            lambda f: (path / f).read_bytes(), desc, banks, name, context
        )
    with ZipFile(path) as z:
        if len(set(z.namelist())) != len(z.namelist()):
            raise ValueError("ZIP com caminhos duplicados")
        return read_project(z.read, desc, banks, name, context)


class Art:
    """Decodificação dos oito words do metatile após a divisão do Porymap."""

    def __init__(self, banks, callbacks, addresses, limits):
        self.limits = limits
        self.banks = banks
        self.callbacks = callbacks
        self.identity = digest(
            pack("<4I", *addresses, *callbacks)
            + b"".join(
                block
                for art, tiles, attrs, palettes in banks
                for block in (art, tiles, attrs, *palettes)
            )
        )

    def contains(self, mid):
        cut, primary, secondary = self.limits
        return 0 <= mid < primary or cut <= mid < cut + secondary

    def attr(self, mid):
        return unpack_from("<I", self.banks[mid // 512][2], 4 * (mid % 512))[0]

    def words(self, mid):
        return unpack_from("<8H", self.banks[mid // 512][1], 16 * (mid % 512))

    def image(self, mid):
        words = self.words(mid)
        result = Image.new("RGB", (16, 16))
        for i, word in enumerate(words):
            tile, pal = word & 1023, word >> 12
            art = self.banks[tile // 512][0]
            palette = self.banks[pal >= 6][3][pal]
            colors = [
                tuple((c >> k & 31) * 255 // 31 for k in (0, 5, 10))
                for c in unpack_from("<16H", palette)
            ]
            for n in range(64):
                ink = art[32 * (tile % 512) + n // 2] >> (4 * (n % 2)) & 15
                if i >= 4 and ink == 0:
                    continue
                x, y = n % 8, n // 8
                x = 7 - x if word & 1024 else x
                y = 7 - y if word & 2048 else y
                result.putpixel((x + 8 * (i % 2), y + 8 * (i // 2 % 2)), colors[ink])
        return result


def load(roms, key, project=None):
    return read_map(common(roms), key, project)[:4]


def read_map(games, key, project, with_context=False):
    first, second = games
    lid = same(first.lids[key], second.lids[key], "layout ativo")
    desc, raw, border, frlg = same(first.layout(lid), second.layout(lid), "terreno")
    selected = [desc[k][9:] for k in ("primary_tileset", "secondary_tileset")]
    banks = {k: first.resources[k] for k in selected}

    def addresses(game):
        pair = [pointer(game.data, game.layouts[lid] + i) for i in (16, 20)]
        return pair, [unpack_from("<I", game.data, addr + 20)[0] for addr in pair]

    pair_addr, callbacks = same(*(addresses(g) for g in games), "ponteiros dos bancos")
    width, height = desc["width"], desc["height"]
    name = first.names[key]
    art = Art(tuple(banks.values()), callbacks, pair_addr, first.limits[lid])
    context = None
    if with_context:
        events = same(first.map(key), second.map(key), name)
        context = events, border
    source = (
        raw if project is None else project_grid(project, desc, banks, name, context)
    )
    cut, primary, secondary = first.limits[lid]
    changes = list(edits(raw, source, width, cut, (primary, secondary)))
    grid = Grid(
        width,
        height,
        unpack_from(f"<{width * height}H", source),
        *pair_addr,
        bool(frlg),
    )
    info = {
        "mapa": f"{key[0]}.{key[1]}",
        "nome": name,
        "layout": lid,
        "edicoes": {
            ed: digest(game.data) for ed, game in zip(EDITS, games, strict=True)
        },
        "origem": "ROMs" if project is None else "Porymap",
        "grade": digest(source),
        "grade_rom": digest(raw),
        "bancos": selected,
        "assinatura": art.identity,
        "animacoes": [f"0x{v:08X}" for v in callbacks],
    }
    view = None
    if with_context:
        ids = {name: key for key, name in first.ids.items()}
        links = []
        for row in events["connections"] or ():
            if row["direction"] not in coast.OPPOSITE:
                continue
            target = ids[row["map"]]

            def dimensions(game):
                return unpack_from("<II", game.data, game.layouts[game.lids[target]])

            width, height = same(
                dimensions(first), dimensions(second), "tamanho do vizinho"
            )
            links.append(
                coast.Link(target, row["direction"], row["offset"], width, height)
            )
        boats = tuple(
            (obj["x"], obj["y"])
            for obj in events["object_events"]
            if obj["type"] == "object" and obj["graphics_id"] in coast.BOATS
        )
        view = coast.View(key, grid, art, tuple(links), border, boats)
    return grid, art, info, changes, view


def load_comparison(games, key, camera, via=None, project=None):
    route = [key, camera] + ([via] if via else [])
    if len(set(route)) != len(route):
        raise ValueError("Escolha mapas distintos para a origem, a câmera e o caminho")
    grid, art, info, changes, source = read_map(games, key, project, True)
    target = read_map(games, camera, project, True)[-1]
    through = read_map(games, via, project, True)[-1] if via else None
    extended = same(
        *(coast.projections(game.data, camera) for game in games), "prolongamentos"
    )
    return grid, art, info, changes, (source, target, extended, through)


def analyze(
    grid, art, rect, info, changes, samples, lanes=(), comparison=None, rim=None
):
    hits, active = check(grid, rect, art)
    rules = RULES.copy()
    limits = [
        "Triagem estática. Animações, scripts, movimento e retorno após Continue exigem conferência no jogo."
    ]
    if rim:
        active.append("orla")
        rules["orla"] = coast.RULES["orla"]
        info = dict(info, borda=rim.border.hex())
        open_cells = coast.open_rim(rim, rect)
        if open_cells:
            hits["orla"] = open_cells
        limits.append(
            "Limite declarado. Só verifica mar liso em bordas uniformes de água sem conexão física."
        )
    if comparison is not None:
        source, target, extended, through = comparison
        extra, applied, camera = coast.compare(source, target, rect, extended, through)
        info = dict(info, camera=camera)
        rules.update(coast.RULES)
        hits.update(extra)
        active.extend(applied)
        limits.extend(
            [
                "A grade mostra a origem. A comparação usa até sete colunas e cinco linhas externas. Casas cobertas por outra conexão ficam fora da análise de bancos.",
                "O teste de barcos verifica os centros dos dois modelos da Ilha 5. Não simula clones.",
            ]
        )
        if through:
            limits.append(
                "A projeção pela quina usa dois deslocamentos. A rotina de borda pode substituir peças."
            )
        if "prolongamento" in active:
            limits.append(
                "O prolongamento usa a tabela do #316. Filtros adicionais de câmera podem mudar o contorno."
            )
    else:
        limits.append(
            "Sem segunda câmera. Bancos vizinhos e sobreposição de barcos não foram comparados."
        )
    if lanes:
        active.append("saida")
        bad = set()
        left, top, right, bottom = rect
        for lane in lanes:
            x, y, u, v = lane
            if (x != u and y != v) or not (
                left <= x <= u <= right and top <= y <= v <= bottom
            ):
                raise ValueError("A faixa deve ser reta e ficar dentro do recorte")
            for point in grid.area(lane):
                # Só para as bocas declaradas de mar comum. Uma faixa em
                # altura 3 ou com correnteza exige um contrato diferente.
                if (
                    grid.word(*point) & 0xFC00 != 0x1000
                    or art.attr(grid.tile(*point)) & 511 != 0x15
                ):
                    bad.add(point)
        if bad:
            hits["saida"] = bad
    for i, stamp in enumerate(samples):
        code = f"exemplo-{i + 1}"
        points = matches(grid, rect, art.identity, stamp)
        active.append(code)
        rules[code] = (
            None,
            stamp["motivo"],
            "Exemplo registrado em " + stamp["origem"],
        )
        if points:
            hits[code] = points
    if not active:
        raise ValueError(
            "Banco sem regra cadastrada. Forneça um exemplo do mesmo banco."
        )
    x0, y0, x1, y1 = rect
    alerts = []
    for code, points in sorted(hits.items()):
        ref, title, reason = rules[code]
        alerts.append(
            {
                "regra": code,
                "titulo": title,
                "origem": ref,
                "explicacao": reason,
                "casas": sorted(points, key=lambda p: (p[1], p[0])),
            }
        )
    blocks = [grid.word(*p) for p in grid.area(rect)]
    attrs = {v & 1023: art.attr(v & 1023) for v in blocks}
    return dict(
        **info,
        area=rect,
        faixas=lanes,
        verificacoes=active,
        alertas=alerts,
        alteracoes=[d for d in changes if x0 <= d["x"] <= x1 and y0 <= d["y"] <= y1],
        limites=limits,
        blocos=blocks,
        atributos=attrs,
        pecas={m: art.words(m) for m in attrs},
    )


def save_report(folder, report, art):
    x0, y0, x1, y1 = report["area"]
    width = x1 - x0 + 1
    images = {mid: art.image(mid) for mid in report["atributos"]}
    frame = Image.new("RGB", (16 * width, 16 * (y1 - y0 + 1)))
    for i, word in enumerate(report["blocos"]):
        frame.paste(images[word & 1023], (16 * (i % width), 16 * (i // width)))
    png = BytesIO()
    frame.save(png, "PNG")
    payload = json.dumps(report, ensure_ascii=False)
    html = Path(__file__).with_name("relatorio_tiles.html").read_text(encoding="utf-8")
    html = html.replace("__PNG__", base64.b64encode(png.getvalue()).decode()).replace(
        "__REPORT__", payload.replace("<", "\\u003c")
    )
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "grade.png").write_bytes(png.getvalue())
    (folder / "diagnostico.json").write_text(payload + "\n", encoding="utf-8")
    (folder / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest="acao")
    scan = sub.add_parser("conferir", help="Gerar relatório HTML, PNG e JSON")
    learn = sub.add_parser("registrar", help="Guardar um padrão por exemplo")
    for cmd in (scan, learn):
        cmd.add_argument("mapa", help="grupo.número, por exemplo 96.12")
        cmd.add_argument(
            "--area", nargs=4, metavar=("X0", "Y0", "X1", "Y1"), type=int, required=True
        )
        cmd.add_argument("--roms", type=Path, default=ROOT / "roms")
        cmd.add_argument(
            "--projeto",
            type=Path,
            help="Pasta ou ZIP completo do Porymap com a grade em edição",
        )
        cmd.add_argument("--saida", type=Path, required=True)
    scan.add_argument(
        "--faixa",
        nargs=4,
        metavar=("X0", "Y0", "X1", "Y1"),
        type=int,
        action="append",
        default=[],
        help="Exigir uma abertura reta de mar comum livre na altura 1. Pode repetir.",
    )
    scan.add_argument(
        "--limite",
        action="store_true",
        help="Verificar o contorno externo sem vizinho na área declarada",
    )
    scan.add_argument(
        "--camera", help="Mapa vizinho que enxerga o recorte, por exemplo 37.52"
    )
    scan.add_argument("--via", help="Mapa intermediário na quina de duas conexões")
    scan.add_argument("--exemplo", type=Path, action="append", default=[])
    scan.add_argument(
        "--exigir-limpo",
        action="store_true",
        help="Sair com código 1 se houver alertas",
    )
    learn.add_argument("--motivo", required=True)
    learn.add_argument(
        "--fisico", action="store_true", help="Incluir colisão e altura na comparação"
    )
    args = parser.parse_args()
    try:

        def key(label):
            group, number = map(int, label.split("."))
            return group, number

        comparison = rim = None
        roms = pair(args.roms)
        if args.acao == "conferir" and args.via and not args.camera:
            parser.error("--via requer --camera")
        if args.acao == "conferir" and args.camera:
            grid, art, info, changes, comparison = load_comparison(
                common(roms),
                key(args.mapa),
                key(args.camera),
                key(args.via) if args.via else None,
                args.projeto,
            )
            if args.limite:
                rim = comparison[0]
        elif args.acao == "conferir" and args.limite:
            grid, art, info, changes, rim = read_map(
                common(roms), key(args.mapa), args.projeto, True
            )
        else:
            grid, art, info, changes = load(roms, key(args.mapa), args.projeto)
        if args.acao == "registrar":
            source = f"{info['nome']} {args.area} · {info['origem']} · {info['grade']}"
            stamp = example(
                grid, args.area, art.identity, args.motivo, source, args.fisico
            )
            with args.saida.open("x", encoding="utf-8") as file:
                json.dump(stamp, file, ensure_ascii=False, indent=2)
            print("Exemplo salvo em", args.saida)
        else:
            samples = [json.loads(path.read_bytes()) for path in args.exemplo]
            report = analyze(
                grid,
                art,
                args.area,
                info,
                changes,
                samples,
                args.faixa,
                comparison,
                rim,
            )
            save_report(args.saida, report, art)
            for alert in report["alertas"]:
                print(
                    alert["titulo"],
                    "·",
                    len(alert["casas"]),
                    "casa · primeira"
                    if len(alert["casas"]) == 1
                    else "casas · primeira",
                    alert["casas"][0],
                )
            print(
                info["nome"],
                "·",
                len(report["alertas"]),
                "tipo de alerta ·"
                if len(report["alertas"]) == 1
                else "tipos de alerta ·",
                args.saida / "index.html",
            )
            return int(args.exigir_limpo and bool(report["alertas"]))
    except (OSError, ValueError, KeyError, BadZipFile) as e:
        parser.error(str(e))


if __name__ == "__main__":
    raise SystemExit(main())
