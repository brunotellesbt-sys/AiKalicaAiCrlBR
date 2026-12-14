"""Reordena os blocos da folha 0x117 da campanha do #230, sem redesenhar os personagens."""
import argparse
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

PARENT = HERE.parent / "gen1-4-golpes-manuais/manifest.json"
START, END = 0x632354, 0x632D54
BEFORE = "9aa63457ea310313897902f8a097940a411631b61400f1cdbf10caa52da9fc8b"
AFTER = "2297d189b5a1768bfa7ef57c8129208fbe7a2852a14daf12c3be711778f117ef"
GFX = 0x117


def transpose(sheet, width, height):
    # Each unit is a horizontal pair of 8x8 4bpp tiles (16x8).
    if len(sheet) != 64 * width * height:
        raise ValueError("Tamanho da folha inesperado")
    return b"".join(sheet[p:p + 64] for x in range(width)
                    for p in range(64 * x, len(sheet), width * 64))


def transform(source):
    if len(source) != 0x2000000 or sha(source[START:END]) != BEFORE:
        raise ValueError("Folha de origem diferente ou já corrigida")
    def ptr(offset):
        return struct.unpack_from("<I", source, offset)[0] - 0x8000000

    info = ptr(0x56E644 + GFX * 4)
    if info != 0x5663F4 or struct.unpack_from("<HHH", source, info + 6) != (256, 16, 32):
        raise ValueError("Formato inesperado do gráfico 0x117")
    frames = ptr(info + 28)
    for i in range(10):
        pos = frames + 8 * i
        if ptr(pos) != START + 256 * i or struct.unpack_from("<H", source, pos + 4)[0] != 256:
            raise ValueError(f"Ponteiro ou tamanho diferente no quadro {i}")
    target = transpose(source[START:END], 10, 4)
    if sha(target) != AFTER or transpose(target, 4, 10) != source[START:END]:
        raise ValueError("A permutação perdeu dados")
    return source[:START] + target + source[END:]


def install(source, edition):
    row = json.loads((HERE / "manifest.json").read_bytes())[edition]
    patch = (HERE / f"{edition}.bps").read_bytes()
    base = json.loads(PARENT.read_bytes())[edition]
    if not sha(source) == row["parent_sha256"] == base["rom_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incompatível em {edition}")
    data = apply(patch, source)
    if sha(data) != row["rom_sha256"] or data != transform(source):
        raise ValueError(f"Montagem inesperada em {edition}")
    return data


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Use uma pasta de saída vazia")
    base = json.loads(PARENT.read_bytes())
    rows = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != base[ed]["rom_sha256"]:
            raise ValueError(f"Confira o #230 de {ed}")
        result = transform(source)
        patch = bps(source, result)
        if apply(patch, source) != result:
            raise ValueError("BPS divergente")
        rows[ed] = dict(parent_sha256=sha(source), rom_sha256=sha(result), bps_sha256=sha(patch))
        (out / name).write_bytes(result)
        (out / f"{ed}.bps").write_bytes(patch)
    (out / "manifest.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base230", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.base230, args.out)
