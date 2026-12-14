"""Corrige Pallet, Rota 115 e Water Path no par da campanha v13."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

PARENT = HERE.parent / "gen1-4-ocupacao-silph"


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

    # Manter um corredor na altura 3 ao lado do mar. A transição entre
    # níveis continua na coluna interna, onde não há contato com água.
    for x, y, top in [(15, 8, 0x11), (18, 19, 0x09)]:
        yield (37, 56), x, y, top, 0x3000 | top
        yield (37, 56), x, y + 1, 0x4011, 0x3011
        yield (37, 56), x - 1, y + 1, 0x4010, 0x0010
        for line in (y, y + 1):
            yield (37, 56), x + 1, line, 0x112B, 0x112A


def deck_attribute(rom):
    # O banco de Pallet também serve a Rota 21 Norte. Somente a ponte
    # (18,25) usa 0x305. Usar a camada do tablado 0x2DA sem trocar 0x71.
    layout = pointer(rom, map_header(rom, 0x2500))
    secondary = pointer(rom, layout + 20)
    attributes = pointer(rom, secondary + 16)
    return attributes + (0x305 - 640) * 4


# O #247 ocupa a entrada de Continue e os bancos 0x4F0000 e 0x4F1000.
# Encadear pela saída da rotina de fachadas, que atende as duas versões.
HOOK, PREVIOUS, START = 0x4EE428, 0x4E9F80, 0x4F2000
SIZE = 208
CODE_SHA = "ba6d88e719d98dcd75fa432aab8361f4b780e6983b65dc5a2a0362a82c7d0caf"


def compile_code():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "resume.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", "-o", obj, HERE / "continue.s"], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def thumb_pointer(at):
    if at % 2 or not 0 <= at < 0x2000000:
        raise ValueError("Destino inválido para Continue")
    return struct.pack("<I", 0x08000001 + at)


def cache_table():
    records = []
    for (group, number), x, y, old, new in edits():
        records.append((group, number, x + 7, y + 7, old, new))
        # O cache da Rota 21 Norte também pode conter as árvores de Pallet.
        if (group, number) == (37, 0) and x < 24:
            records.append((37, 39, x + 7, y - 30 + 7, old, new))
    return b"".join(struct.pack("<4BHH", *row) for row in records) + bytes(2)


def transform(source, code):
    buf = bytearray(source)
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
    if (
        len(code) != SIZE
        or sha(code) != CODE_SHA
        or source[HOOK : HOOK + 4] != thumb_pointer(PREVIOUS)
    ):
        raise ValueError("Continue incompatível")
    payload = code + cache_table()
    if len(payload) > 0x400 or any(source[START : START + 0x400]):
        raise ValueError("Espaço ocupado")
    buf[HOOK : HOOK + 4] = thumb_pointer(START)
    buf[START : START + len(payload)] = payload
    return bytes(buf)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    if (
        sha(target) != row["rom_sha256"]
        or transform(source, target[START : START + SIZE]) != target
    ):
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((PARENT / "manifest.json").read_bytes())
    result = {}
    code = compile_code()
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #245")
        target = transform(source, code)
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
