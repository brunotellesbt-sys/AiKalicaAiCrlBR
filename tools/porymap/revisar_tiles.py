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
from mapa import ROOT, edits, pointer
from migrar import common, equivalent, pair, same
from padroes import RULES, Grid, check, example, matches
from PIL import Image


def digest(data):
    return sha256(data).hexdigest()


def read_project(read, desc, banks, name):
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


def project_grid(path, desc, banks, name):
    if path.is_dir():
        return read_project(lambda f: (path / f).read_bytes(), desc, banks, name)
    with ZipFile(path) as z:
        if len(set(z.namelist())) != len(z.namelist()):
            raise ValueError("ZIP com caminhos duplicados")
        return read_project(z.read, desc, banks, name)


class Art:
    """Decodificação dos oito words do metatile após a divisão do Porymap."""

    def __init__(self, banks, callbacks, addresses):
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
    games = common(roms)
    first, second = games
    lid = same(first.lids[key], second.lids[key], "layout ativo")
    desc, raw, _, frlg = same(first.layout(lid), second.layout(lid), "terreno")
    selected = [desc[k][9:] for k in ("primary_tileset", "secondary_tileset")]
    banks = {k: first.resources[k] for k in selected}

    def addresses(game):
        pair = [pointer(game.data, game.layouts[lid] + i) for i in (16, 20)]
        return pair, [unpack_from("<I", game.data, addr + 20)[0] for addr in pair]

    pair_addr, callbacks = same(*(addresses(g) for g in games), "ponteiros dos bancos")
    width, height = desc["width"], desc["height"]
    name = first.names[key]
    art = Art(tuple(banks.values()), callbacks, pair_addr)
    source = raw if project is None else project_grid(project, desc, banks, name)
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
        "edicoes": {k: digest(v) for k, v in roms.items()},
        "origem": "ROMs" if project is None else "Porymap",
        "grade": digest(source),
        "grade_rom": digest(raw),
        "bancos": selected,
        "assinatura": art.identity,
        "animacoes": [f"0x{v:08X}" for v in callbacks],
    }
    return grid, art, info, changes


def analyze(grid, art, rect, info, changes, samples, lanes=()):
    hits, active = check(grid, rect, art)
    rules = RULES.copy()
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
        group, number = map(int, args.mapa.split("."))
        grid, art, info, changes = load(pair(args.roms), (group, number), args.projeto)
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
            report = analyze(grid, art, args.area, info, changes, samples, args.faixa)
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
                "tipos de alerta ·",
                args.saida / "index.html",
            )
            return int(args.exigir_limpo and bool(report["alertas"]))
    except (OSError, ValueError, KeyError, BadZipFile) as e:
        parser.error(str(e))


if __name__ == "__main__":
    raise SystemExit(main())
