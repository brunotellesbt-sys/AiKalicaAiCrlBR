"""Mantém a sequência de Wally e Norman independente da ordem de ginásios."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/rom_hacks"), str(ROOT / "tools/unova")]
from bps import apply
from remove_hm_walls import bps

PARENT = json.loads((HERE.parent / "gen1-4-campaign-v11/validation.json").read_bytes())
READY = 0x2C13FE
INCREMENTS = (0x2B63CD, 0x2B8469, 0x2C7C54, 0x2CCCDA)
ORIGINAL = bytes.fromhex("218540020006001ae33808 218540060006041ae33808 168540060003")
# Journey_NormanReady, chamado no carregamento do ginásio. O estado 8 de
# revanche volta a ser escolhido pelo OnTransition após o Hall da Fama.
FIXED = bytes.fromhex(
    "2b610b06018b342908"  # Balance Badge -> rotina nativa de Petalburg que restaura 7 e retorna
    "218540020006001ae33808"  # estados 0 e 1 pertencem ao tutorial
    "168540060003"  # restante sem insígnia -> Norman disponível
    "0000"
)


def build(edition, source):
    if sha256(source).hexdigest() != PARENT[edition]["rom_sha256"]:
        raise ValueError("Use a ROM Gen 1–4 da edição indicada no manifesto v11.")
    out = bytearray(source)

    def replace(pos, expected, result):
        if len(expected) != len(result) or source[pos : pos + len(expected)] != expected:
            raise ValueError(f"Trecho divergente em {pos:#x}")
        out[pos : pos + len(result)] = result

    # Confere o chamador, a rotina existente de pós-vitória e o retorno curto.
    for offset, pattern in ((0x2BE5F2, "04fe132c08"), (0x29348B, "168540070003"), (0x38E31A, "03")):
        if not source.startswith(bytes.fromhex(pattern), offset):
            raise ValueError(f"Destino divergente em {offset:#x}")
    replace(READY, ORIGINAL, FIXED)
    # Neutraliza somente o operando do addvar de Brawly, Flannery, Wattson
    # e Roxanne. Mantém as chamadas seguintes e as recompensas originais.
    add = bytes.fromhex("1785400100")
    if source.count(add) != len(INCREMENTS):
        raise ValueError("Contagem inesperada de incrementos")
    for pos in INCREMENTS:
        replace(pos, add, bytes.fromhex("1785400000"))
    return bytes(out)


def package(edition, source, directory):
    result = build(edition, source)
    patch = bps(source, result)
    if apply(patch, source) != result:
        raise ValueError("Falha ao reaplicar o BPS")
    (directory / f"{edition}.bps").write_bytes(patch)
    return {
        "parent_sha256": sha256(source).hexdigest(),
        "patch_sha256": sha256(patch).hexdigest(),
        "rom_sha256": sha256(result).hexdigest(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = build(args.edition, args.source.read_bytes())
    expected = json.loads((HERE / "validation.json").read_bytes())[args.edition]["rom_sha256"]
    if sha256(result).hexdigest() != expected:
        raise ValueError("Hash de saída divergente.")
    with args.output.open("xb") as output:
        output.write(result)
    print(expected)
