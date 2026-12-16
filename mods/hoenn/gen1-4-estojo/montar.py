"""Posiciona o estojo local de 24 insígnias no cartão da Gen 1–4."""

from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/unova"), str(ROOT / "tools/rom_hacks")]
from bps import apply
from remove_hm_walls import bps


def digest(data):
    return sha256(data).hexdigest()


def changes():
    # DrawStarsAndBadgesOnCard, Thumb. A arte local já tem oito molduras de
    # 16 × 16 nas linhas 15 e 16. O cartão de link sai antes de desenhá-las.
    yield 0x22E868, 0x220D, 0x220F  # movs r2, #15
    yield 0x22E870, 0x449B, 0x46C0  # linha fixa na arte do cartão local
    yield 0x22E8CA, 0x465B, 0x230D  # conservar limpeza original de 13 a 16

    # Hoenn e o caminho compartilhado por Kanto e Extras. O texto começa
    # quatro pixels abaixo da origem. A barra da fração sobe mais um pixel.
    # Janela em (8,8), faixa de (86,111) até (196,119), ambas inclusivas.
    x, y, width, height = 78, 103, 111, 9
    for start in (0x22E934, 0x22EA3A):
        yield start, 0x230E, 0x2300 | height
        yield start + 4, 0x33B2, 0x3300 | (width - height)
        yield start + 6, 0x2218, 0x2200 | x
        yield start + 8, 0x2100, 0x2111  # PIXEL_FILL(1), fundo branco
        yield start + 14, 0x3B40, 0x3B00 | (width - y)
        yield start + 26, 0x2218, 0x2200 | (x + 5)
        yield start + 38, 0x3381, 0x3300 | (1 + y - 3)  # r3 começa em -1


def transform(source, reverse=False):
    result = bytearray(source)
    for at, old, new in changes():
        if reverse:
            old, new = new, old
        if result[at : at + 2] != old.to_bytes(2, "little"):
            raise ValueError(f"Instrução de cartão divergente em {at:#x}")
        result[at : at + 2] = new.to_bytes(2, "little")
    return bytes(result)


def metadata(edition):
    return json.loads((HERE / "manifest.json").read_bytes())[edition]


def parent(target, edition):
    row = metadata(edition)
    source = transform(target, reverse=True)
    if digest(source) != row["parent_sha256"] or digest(target) != row["rom_sha256"]:
        raise ValueError(f"Cartão ou base incorreta em {edition}")
    return source


def install(source, edition):
    row = metadata(edition)
    patch = (HERE / f"{edition}.bps").read_bytes()
    if digest(source) != row["parent_sha256"] or digest(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {edition}")
    rom = transform(source)
    if digest(rom) != row["rom_sha256"] or apply(patch, source) != rom:
        raise ValueError(f"Montagem divergente em {edition}")
    return rom


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    prior = json.loads((HERE.parent / "gen1-4-recuo/manifest.json").read_bytes())
    rows = {}
    for edition in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
        source = (folder / name).read_bytes()
        if digest(source) != prior[edition]["rom_sha256"]:
            raise ValueError(f"Use a base {edition} do #257")
        rom = transform(source)
        patch = bps(source, rom)
        if apply(patch, source) != rom or transform(rom, reverse=True) != source:
            raise ValueError(f"Falha na reconstrução de {edition}")
        rows[edition] = dict(
            parent_sha256=digest(source),
            rom_sha256=digest(rom),
            bps_sha256=digest(patch),
        )
        (out / name).write_bytes(rom)
        (out / f"{edition}.bps").write_bytes(patch)
    (out / "manifest.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    build(args.folder, args.out)
