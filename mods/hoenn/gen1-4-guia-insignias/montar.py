"""Consulta de líderes no cartão da Gen 1–4."""

from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/unova"), str(ROOT / "tools/rom_hacks")]
from bps import apply
from remove_hm_walls import bps


def digest(data):
    return sha256(data).hexdigest()


# A ordem é a dos bits de cada banco do cartão, independente da ordem de vitória.
BADGES = (
    ("ROXANNE", "RUSTBORO"),
    ("BRAWLY", "DEWFORD"),
    ("WATTSON", "MAUVILLE"),
    ("FLANNERY", "LAVARIDGE"),
    ("NORMAN", "PETALBURG"),
    ("WINONA", "FORTREE"),
    ("TATE E LIZA", "MOSSDEEP"),
    ("JUAN", "SOOTOPOLIS"),
    ("BROCK", "PEWTER"),
    ("MISTY", "CERULEAN"),
    ("LT SURGE", "VERMILION"),
    ("ERIKA", "CELADON"),
    ("KOGA", "FUCHSIA"),
    ("SABRINA", "SAFFRON"),
    ("BLAINE", "CINNABAR"),
    ("BLUE", "VIRIDIAN"),
    ("MORTY", "LAVENDER"),
    ("WHITNEY", "LILYCOVE"),
    ("STEVEN", "EVER GRANDE"),
    ("BUGSY", "FALLARBOR"),
    ("CANDICE", "SLATEPORT"),
    ("CLAIR", "SIX ISLAND"),
    ("KAREN", "THREE ISLAND"),
    ("OAK", "PALLET LAB"),
)
START = 0x4F3B90


def table():
    from runpy import run_path

    encode = run_path(str(HERE.parent / "gen1-4-paginas-estojo/montar.py"))["encode"]
    rows = [encode("< >  GUIA DE GINASIOS")]
    for i, (leader, city) in enumerate(BADGES):
        rows.append(encode(f"<{i % 8 + 1}> {leader}  {city}"))
    if len(rows) != 25 or max(map(len, rows)) > 26:
        raise ValueError("Tabela fora do espaço reservado")
    return (
        b"".join(row.ljust(26, bytes(1)) for row in rows)
        + encode("FALTA")
        + encode("OK")
    )


def branch(at, offset):
    delta = START + offset - at - 4
    if delta % 2 or not -(1 << 22) <= delta < (1 << 22):
        raise ValueError("Destino fora do alcance do BL Thumb")
    return pack("<HH", 0xF000 | (delta >> 12 & 2047), 0xF800 | (delta >> 1 & 2047))


def changes():
    code = (HERE / "guia.bin").read_bytes()
    body = code + table()
    if len(code) != 0xE0 or START + len(body) > 0x4F3F0C:
        raise ValueError("Área livre do cartão excedida")
    yield START, bytes(len(body)), body
    yield 0x22E8DC, bytes.fromhex("867b1130"), branch(0x22E8DC, 0x4A)
    yield 0x22E960, bytes.fromhex("02210120"), branch(0x22E960, 0x54)
    # Sem seleção, devolve A/B ao leitor original. Com seleção, redesenha o cartão.
    yield (
        0x22FF8E,
        bytes.fromhex("c12189000b42e6d09b05"),
        (branch(0x22FF8E, 0) + bytes.fromhex("0028e6d007e0")),
    )


def transform(source, reverse=False):
    result = bytearray(source)
    for at, old, new in changes():
        if reverse:
            old, new = new, old
        if len(old) != len(new) or result[at : at + len(old)] != old:
            raise ValueError(f"Cartão divergente em {at:#x}")
        result[at : at + len(new)] = new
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
    prior = json.loads(
        (HERE.parent / "gen1-4-paginas-estojo/manifest.json").read_bytes()
    )
    rows = {}
    for edition in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
        source = (folder / name).read_bytes()
        if digest(source) != prior[edition]["rom_sha256"]:
            raise ValueError(f"Use a base {edition} com as páginas do #266")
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
