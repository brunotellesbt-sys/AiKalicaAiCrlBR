"""Corrige o gráfico 0x117 e os terrenos de Pallet e da Rota 115 após o #230."""

import argparse
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

PARENT = HERE.parent / "gen1-4-golpes-manuais"
ART = 0x632354
TABLE = 0x56C158
OLD = "9aa63457ea310313897902f8a097940a411631b61400f1cdbf10caa52da9fc8b"
NEW = "2297d189b5a1768bfa7ef57c8129208fbe7a2852a14daf12c3be711778f117ef"


def terrain(rom, group, number):
    layout = pointer(rom, map_header(rom, group << 8 | number))
    width, height = struct.unpack_from("<II", rom, layout)
    return width, height, pointer(rom, layout + 12)


def edits():
    # Água da baía. Não ocupar a coluna navegável x=6 com uma rocha nova.
    for y, old in [(42, 0x0749), (43, 0x0751)]:
        yield (0, 30), 7, y, old, 0x1170
    # Fragmento horizontal ao sul, também visível no mGBA.
    for x, old in [(1, 0x0750), (2, 0x0751)]:
        yield (0, 30), x, 48, old, 0x1170
    # Retirar três árvores completas. Deixar o centro livre entre os canteiros.
    for x in range(12, 18):
        for y, top in enumerate((0x340E, 0x341E, 0x3426), 27):
            flower = y == 28 and x not in (14, 15)
            yield (37, 0), x, y, top + x % 2, 0x3004 if flower else 0x3001
    # Completar as copas da primeira fileira da Rota 21 Norte pelo lado de Pallet.
    for x in (*range(6), *range(18, 24)):
        middle = {5: 0x417, 18: 0x416}.get(x, 0x414 + x % 2)
        yield (37, 0), x, 29, 0x3426 + x % 2, middle


def deck_attribute(rom):
    # O banco de Pallet também serve a Rota 21 Norte. Somente a ponte
    # (18,25) usa 0x305. Usar a camada do tablado 0x2DA sem trocar 0x71.
    layout = pointer(rom, map_header(rom, 0x2500))
    secondary = pointer(rom, layout + 20)
    attributes = pointer(rom, secondary + 16)
    return attributes + (0x305 - 640) * 4


def transform(source):
    buf = bytearray(source)
    sheet = source[ART : ART + 2560]
    if sha(sheet) != OLD:
        raise ValueError("Folha 0x117 inesperada")
    for i in range(10):
        if struct.unpack_from("<II", source, TABLE + i * 8) != (
            0x08000000 + ART + i * 256,
            256,
        ):
            raise ValueError(f"Pose {i} fora da tabela esperada")
    # Dez poses de 16x32. Cada faixa tem dois tiles de 8x8 em 4 bpp.
    buf[ART : ART + 2560] = b"".join(
        sheet[64 * i : 64 * (i + 1)] for pose in range(10) for i in range(pose, 40, 10)
    )
    if sha(buf[ART : ART + 2560]) != NEW:
        raise ValueError("Ordem de poses divergente")
    for room, x, y, old, new in edits():
        width, height, start = terrain(source, *room)
        at = start + 2 * (width * y + x)
        if (
            not (0 <= x < width and 0 <= y < height)
            or struct.unpack_from("<H", buf, at)[0] != old
        ):
            raise ValueError((room, x, y, "terreno divergente"))
        struct.pack_into("<H", buf, at, new)
    attribute = deck_attribute(source)
    if struct.unpack_from("<I", source, attribute)[0] != 0x71:
        raise ValueError("Ponte sul de Pallet inesperada")
    struct.pack_into("<I", buf, attribute, 0x20000071)
    return bytes(buf)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    if sha(target) != row["rom_sha256"] or transform(source) != target:
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((PARENT / "manifest.json").read_bytes())
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #230")
        target = transform(source)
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
