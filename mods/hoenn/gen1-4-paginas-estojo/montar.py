"""Mostra a página e os botões do estojo no cartão da Gen 1–4."""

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


def encode(text):
    # Fonte pequena do cartão. # e * são as contagens da página e da campanha.
    alphabet = {
        " ": b"\x00",
        "/": b"\xba",
        "<": b"\x7b",
        ">": b"\x7c",
        "#": b"\xfd\x02",
        "*": b"\xfd\x03",
    }
    for start, letters in [(0xBB, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), (0xA1, "0123456789")]:
        alphabet.update({ch: bytes([start + i]) for i, ch in enumerate(letters)})
    return b"".join(alphabet[ch] for ch in text) + b"\xff"


def caption(region, page):
    text = encode(f"L<{page}/3>R  {region} #/8 TOTAL */24")
    if len(text) != 32:
        raise ValueError("Legenda fora do espaço reservado no cartão")
    return text


def changes():
    # Janela em (8,8). A faixa x=70..219 mantém y=111..119 do #263.
    # A largura vai para r3 depois da altura (9), antes de calcular y=103.
    yield 0x22E938, b"\x66\x33", b"\x8d\x33"  # adds r3, #141
    yield 0x22E93A, b"\x4e\x22", b"\x3e\x22"  # movs r2, #62
    yield 0x22E942, b"\x08\x3b", b"\x2f\x3b"  # subs r3, #47
    yield 0x22E94E, b"\x53\x22", b"\x41\x22"  # movs r2, #65

    # Depois de expandir a legenda em r4, Kanto e Extras duplicavam a
    # chamada de desenho de Hoenn. O bloco comum usa r6 para a página.
    # O desvio Thumb libera 32 bytes da cópia para guardar a terceira legenda.
    origin, shared = 0x22EA3A, 0x22E934
    branch = 0xE000 | (((shared - origin - 4) // 2) & 0x7FF)
    duplicate = bytes.fromhex(
        "0923019366334e22112101200093083b1ef0abfd01231c375b425322002101200294"
    )
    yield origin, duplicate, pack("<H", branch) + caption("HOENN", 1)

    def pointer(offset):
        return pack("<I", 0x08000000 + offset)

    # EXTRA permanece no mesmo endereço. Os três ponteiros são exclusivos.
    yield 0x22EAC0, pointer(0x452382), pointer(origin + 2)
    yield 0x22EAC8, pointer(0x45236A), pointer(0x452372)
    prior = b"".join(
        encode(f"{r} #/8  TOTAL */24") for r in ("EXTRA", "KANTO", "HOENN")
    )
    yield 0x452352, prior[:64], caption("EXTRA", 3) + caption("KANTO", 2)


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
    prior = json.loads((HERE.parent / "gen1-4-camera-114/manifest.json").read_bytes())
    rows = {}
    for edition in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
        source = (folder / name).read_bytes()
        if digest(source) != prior[edition]["rom_sha256"]:
            raise ValueError(f"Use a base {edition} com a câmera do #265")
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
