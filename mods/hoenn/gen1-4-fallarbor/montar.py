"""Monta o exterior de Fallarbor e as duas divisas sobre o par do #254."""

import argparse
from pathlib import Path
from runpy import run_path
import struct
import json

HERE = Path(__file__).resolve().parent
COAST = run_path(str(HERE.parent / "gen1-4-costa-234/montar.py"))
terrain, map_header, pointer, sha, bps, apply = (
    COAST[name] for name in ("terrain", "map_header", "pointer", "sha", "bps", "apply")
)
APPEND, GRID, END = 0x4F2630, 0x4F3000, 0x4F3460


def edits():
    seen = set()
    for line in (HERE / "terreno.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        where, a, b = line.split("|")
        n, x, y = map(int, where.split())
        for i, (old, new) in enumerate(zip(a.split(), b.split(), strict=True)):
            key = (n, x + i, y)
            if key in seen or n not in (13, 28, 29):
                raise ValueError(key)
            seen.add(key)
            yield (*key, int(old, 16), int(new, 16))


def views(n, x, y):
    # Y é comum às três conexões horizontais. A janela tem 15 por 14.
    yield n, x
    if n == 13:
        if x < 7:
            yield 29, x + 40
        if x >= 13 and y < 20:
            yield 28, x - 20
    elif n == 28 and x < 7:
        yield 13, x + 20
    elif n == 29 and x >= 33 and y < 26 + 6:
        # O mapa antigo também guardava a vista da Rota 114 ao sul da cidade.
        yield 13, x - 40


def extension():
    return b"".join(
        struct.pack("<4BHH", 0, m, u + 7, y + 7, old, new)
        for n, x, y, old, new in edits()
        for m, u in views(n, x, y)
    ) + bytes(2)


def attach(source):
    # Não substituir as rotinas de migração instaladas pelos ginásios e pela costa.
    prev = COAST["PREVIOUS"]
    start, end = COAST["START"], COAST["CODE_END"]
    prefix = COAST["PREFIX"] + COAST["extension"](source)[:-2]
    if (
        source[prev["HOOK"] : prev["HOOK"] + 4] != prev["thumb_pointer"](start)
        or sha(source[start:end]) != prev["CODE_SHA"]
        or source[end:APPEND] != prefix
    ):
        raise ValueError("Continue anterior divergente")
    table = extension()
    if APPEND + len(table) > GRID or any(source[APPEND:END]):
        raise ValueError("Faixa do Continue ou do terreno indisponível")
    layout = pointer(source, map_header(source, 13))
    w, h, old = terrain(source, 0, 13)
    if (w, h, old) != (20, 26, 0x12DB218):
        raise ValueError("Layout de Fallarbor divergente")
    target = bytearray(source)
    target[APPEND : APPEND + len(table)] = table
    # Manter a grade original para os leitores históricos. Só o layout 0.13
    # passa a apontar para a cópia que comporta a mata abaixo da área jogável.
    target[GRID : GRID + w * h * 2] = source[old : old + w * h * 2]
    target[GRID + w * h * 2 : END] = struct.pack("<40H", *([0x03FF] * 40))
    struct.pack_into("<I", target, layout + 4, 28)
    struct.pack_into("<I", target, layout + 12, 0x08000000 + GRID)
    for n, x, y, a, b in edits():
        width, height, o = terrain(target, 0, n)
        pos = o + 2 * (y * width + x)
        if (
            not (0 <= x < width and 0 <= y < height)
            or struct.unpack_from("<H", target, pos)[0] != a
        ):
            raise ValueError((n, x, y, "terreno divergente"))
        if a != 0x03FF and not a & 0x400 and b & 0x400:
            raise ValueError((n, x, y, "bloqueio novo"))
        struct.pack_into("<H", target, pos, b)
    if 0x03FF in struct.unpack_from("<40H", target, GRID + w * h * 2):
        raise ValueError("Copa incompleta")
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
    ref = json.loads((HERE.parent / "gen1-4-costa-234" / "manifest.json").read_bytes())
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #254")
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
