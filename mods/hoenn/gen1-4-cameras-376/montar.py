"""Completar a vista do tablado da Rota 12 antes de chegar a Coast07."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-passagem-segura/manifest.json"
camera = run_path(str(HERE.parent / "gen1-4-curvas-surf/montar.py"))
DIR, Campaign = camera["DIR"], camera["Campaign"]
SEA, BEACH, COAST, ROUTE = (90, 0), (96, 6), (90, 2), (37, 30)
STAMPS = 0x46F768  # após os sete padrões movidos pelo #374
BANDS, END = 0x479260, 0x479400  # fim da reserva das vistas do #374


def install(data, edition):
    return camera["transform"](data, edition, False, HERE)


def parent(data, edition):
    return camera["transform"](data, edition, True, HERE)


def views(game):
    """Sea000 (0,0) = J503 (22,46) = praia (7,56). Só o fundo vazio."""
    layouts = [game.layouts[game.lids[k]] for k in (SEA, BEACH, COAST, ROUTE)]
    if len({game.data[p + 16:p + 24] for p in layouts}) != 1:
        raise ValueError("Bancos da câmera e da Rota 12 divergentes")
    if [game.lids[k] for k in (SEA, BEACH, COAST, ROUTE)] != [1121, 1833, 1123, 503]:
        raise ValueError("Rever as conexões da Rota 12")
    desc, grid, *_ = game.layout(503)
    water = 0x12B
    sea = {}
    # O jogador mais a oeste está em x=1. À esquerda vê até x=-6.
    # Em x=0, a coluna de recifes de Sea000 tem prioridade até y=5.
    for y in range(13):
        for x in range(-6, 0 if y < 6 else 1):
            pos = (46 + y) * desc["width"] + 22 + x
            tile = unpack_from("<H", grid, 2 * pos)[0] & 1023
            if tile != water:
                sea[x, y] = tile
    yield SEA, sea
    yield BEACH, {(x + 7, y + 56): v for (x, y), v in sea.items() if y < 6}


def project(source):
    game = Campaign(source)
    raw = bytearray(source)
    entries = list(views(game))
    first = DIR + 53 * 8
    art = first + 4
    size = len(entries) * 8
    if (any(source[first:art]) or any(source[STAMPS:STAMPS + size])
            or STAMPS + size > 0x46F800):
        raise ValueError("Rever a sentinela e a reserva de padrões")
    # Cada entrada nova desloca um padrão de quatro metatiles. Atualizar
    # todas as referências antigas sem mudar o valor que o leitor devolve.
    raw[STAMPS:STAMPS + size] = source[art:art + size]
    seen = set()
    for slot in range(DIR, first, 8):
        ptr, off, length = unpack_from("<IHH", source, slot)
        if not ptr or ptr in seen or length % 6:
            raise ValueError("Índice anterior inválido")
        seen.add(ptr)
        for ref in range(DIR + off + 4, DIR + off + length, 6):
            value = unpack_from("<H", source, ref)[0]
            if art <= DIR + value < art + size:
                pack_into("<H", raw, ref, value + STAMPS - art)
    cursor = BANDS
    for key, points in entries:
        lid = game.lids[key]
        ptr = 0x08000000 + game.layouts[lid]
        if ptr in seen or list(game.lids.values()).count(lid) != 1:
            raise ValueError(f"Layout compartilhado ou já tratado em {key}")
        records = b"".join(
            pack("<4BH", x + 7, u + 7, y + 7, v + 7, tile | 0x8000)
            for x, u, y, v, tile in camera["rectangles"](points)
        )
        if cursor + len(records) > END or any(source[cursor:cursor + len(records)]):
            raise ValueError("Reserva das vistas ocupada")
        raw[cursor:cursor + len(records)] = records
        pack_into("<IHH", raw, first, ptr, cursor - DIR, len(records))
        cursor += len(records)
        first += 8
    pack_into("<I", raw, first, 0)
    return bytes(raw)


def build(base, out):
    expected = json.loads(BASE.read_bytes())
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    out.mkdir(parents=True, exist_ok=True)
    meta = {"arquivos": []}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (base / name).read_bytes()
        digest = sha256(source).hexdigest()
        if digest != expected[ed]["rom_sha256"]:
            raise ValueError(f"Usar {ed} após o #375")
        result = project(source)
        (out / name).write_bytes(result)
        row = meta[ed] = {"parent_sha256": digest, "rom_sha256": sha256(result).hexdigest()}
        for suffix, a, b in [("", source, result), ("-volta", result, source)]:
            blob = bps(a, b)
            if apply(blob, a) != b:
                raise ValueError("Patch inconsistente")
            (out / (ed + suffix + ".bps")).write_bytes(blob)
            row[ed + suffix + "_sha256"] = sha256(blob).hexdigest()
        print(ed, row["rom_sha256"])
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
