"""Completa o cais de Cinnabar e as margens de 37.8, 37.30 e 37.61."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

PREVIOUS = run_path(str(HERE.parent / "gen1-4-pallet-rota115/montar.py"))
terrain = PREVIOUS["terrain"]
START = PREVIOUS["START"]
CODE_END = START + PREVIOUS["SIZE"]
PREFIX = PREVIOUS["cache_table"]()[:-2]
APPEND = CODE_END + len(PREFIX)
LIMIT = 0x4F2800


def edits():
    # A tábua da esquerda começa na mesma coluna que a fachada.
    yield 8, 4, 15, 0x112B, 0xF3F8
    yield 8, 5, 15, 0x112B, 0xF3F9
    yield 8, 6, 15, 0xF3F8, 0xF3F9
    for y in (5, 6):
        yield 8, 23, y, 0x112B, 0x112A
    # Atrás do ginásio, a borda do telhado ocupava a água navegável.
    # Conservar beiral, parede e porta. Retirar só a fileira intermediária.
    for x, top in enumerate((0x0681, 0x0682, 0x1283, 0x1283, 0x1283, 0x1284), 17):
        middle = 0x0541 if x == 17 else 0x0543 if x == 22 else 0x0542
        yield 8, x, 0, top, 0x112B
        yield 8, x, 1, middle, 0x0400 | (top & 0x03FF)
    # Ilha do item, passarelas e casa azul. Os dois últimos têm madeira acima.
    yield 30, 20, 35, 0x112B, 0x1129
    for top, bottom in ((36, 39), (56, 59), (84, 88)):
        for y in range(top, bottom + 1):
            yield 30, 20, y, 0x112B, 0x112A
        yield 30, 20, bottom + 1, 0x112B, 0x1131
    # Contornar também a base do gramado entre os rochedos.
    for y in range(2, 5):
        yield 61, 67, y, 0x112B, 0x112A
    yield 61, 60, 4, 0x112B, 0x112C
    yield 61, 60, 5, 0x112B, 0x1130
    for x in range(61, 67):
        yield 61, x, 5, 0x112B, 0x1123
    yield 61, 67, 5, 0x112B, 0x1131


def deck_attributes(rom):
    layout = pointer(rom, map_header(rom, 0x2508))
    attributes = pointer(rom, pointer(rom, layout + 20) + 16)
    for tile in (0x3F8, 0x3F9, 0x3FA):
        yield attributes + 4 * (tile - 640)


def views(rom, n, x, y):
    """Coordenadas locais e nas faixas copiadas pelos vizinhos ao salvar."""
    yield 37, n, x, y
    w, h, _ = terrain(rom, 37, n)
    header = map_header(rom, 0x2500 + n)
    links = pointer(rom, header + 12)
    count = struct.unpack_from("<I", rom, links)[0]
    entries = pointer(rom, links + 4)
    for i in range(count):
        direction, delta, g, m = struct.unpack_from("<IiBB", rom, entries + 12 * i)
        width, height, _ = terrain(rom, g, m)
        if direction in (1, 2):
            u = x - delta
            v = y - h if direction == 1 else y + height
            if 0 <= u < width and -7 <= v < height + 6:
                yield g, m, u, v
        elif direction in (3, 4):
            u = x + width if direction == 3 else x - w
            v = y - delta
            if -7 <= u < width + 7 and 0 <= v < height:
                yield g, m, u, v


def extension(rom):
    records = bytearray()
    for n, x, y, old, new in edits():
        for g, m, u, v in views(rom, n, x, y):
            records.extend(struct.pack("<4BHH", g, m, u + 7, v + 7, old, new))
    return bytes(records) + bytes(2)


def attach(source):
    target = bytearray(source)
    for n, x, y, old, new in edits():
        w, h, o = terrain(source, 37, n)
        pos = o + 2 * (w * y + x)
        if (
            not (0 <= x < w and 0 <= y < h)
            or struct.unpack_from("<H", target, pos)[0] != old
        ):
            raise ValueError((n, x, y, "Terreno divergente"))
        struct.pack_into("<H", target, pos, new)
    for pos in deck_attributes(source):
        if struct.unpack_from("<I", source, pos)[0] != 0x71:
            raise ValueError("Camada de Cinnabar divergente")
        struct.pack_into("<I", target, pos, 0x20000071)
    hook = PREVIOUS["HOOK"]
    if (
        source[hook : hook + 4] != PREVIOUS["thumb_pointer"](START)
        or sha(source[START:CODE_END]) != PREVIOUS["CODE_SHA"]
        or source[CODE_END:APPEND] != PREFIX
    ):
        raise ValueError("Continue do #248 divergente")
    table = extension(source)
    if APPEND + len(table) > LIMIT or any(source[APPEND:LIMIT]):
        raise ValueError("Espaço da tabela de Continue ocupado")
    target[APPEND : APPEND + len(table)] = table
    return bytes(target)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    if sha(target) != row["rom_sha256"] or attach(source) != target:
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-nicolas" / "manifest.json").read_bytes())
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #253")
        target = attach(source)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(
            parent_sha256=sha(source), rom_sha256=sha(target), bps_sha256=sha(patch)
        )
        (out / f"{ed}.bps").write_bytes(patch)
        (out / name).write_bytes(target)
    (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.folder, args.out)
