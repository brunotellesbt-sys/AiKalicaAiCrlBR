"""Corrige o retorno a Norman e a presença de Steven em Mossdeep na Gen 1–4."""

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
RECOVERY = HERE.parent / "gen1-4-eon-ticket"
TICKET = json.loads((RECOVERY / "recuperacao.json").read_bytes())


def combine(edition, source):
    patch = (RECOVERY / f"{edition}-recuperacao.bps").read_bytes()
    if sha256(patch).hexdigest() != TICKET[edition]["patch_sha256"]:
        raise ValueError("BPS de recuperação do Eon Ticket divergente")
    result = apply(patch, source)
    if sha256(result).hexdigest() != TICKET[edition]["rom_sha256"]:
        raise ValueError("Saída de recuperação do Eon Ticket divergente")
    return result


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


def build(edition, source, combined=False):
    if sha256(source).hexdigest() != PARENT[edition]["rom_sha256"]:
        raise ValueError("Use a ROM Gen 1–4 da edição indicada no manifesto v11.")
    if combined:
        source = combine(edition, source)
    return repair(source, combined)


def repair(source, combined):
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
    if combined:
        # JourneyStoryObjectVisible ocultava o próprio interlocutor de Dive
        # quando o Centro Espacial já estava completo. Só o script de Steven
        # em casa volta a obedecer à flag nativa de presença (0x3C7).
        if source[0x1790F0:0x1790F4] != bytes.fromhex("91c82d08") or source[
            0x178FEC:0x178FF2
        ] != bytes.fromhex("012002bc0847"):
            raise ValueError("Script ou retorno da casa de Steven divergente")
        replace(0x178FB0, bytes.fromhex("4f4b984243d0"), bytes.fromhex("4f4b98421ad0"))
    return bytes(out)


def package(edition, source, directory, combined=False):
    result = build(edition, source, combined)
    patch = bps(source, result)
    if apply(patch, source) != result:
        raise ValueError("Falha ao reaplicar o BPS")
    (directory / f"{edition}.bps").write_bytes(patch)
    record = {
        "parent_sha256": sha256(source).hexdigest(),
        "patch_sha256": sha256(patch).hexdigest(),
        "rom_sha256": sha256(result).hexdigest(),
    }

    if combined:
        updated = combine(edition, source)
        delta = bps(updated, result)
        if (
            apply(delta, updated) != result
            or sum(a != b for a, b in zip(updated, result, strict=True)) != 30
        ):
            raise ValueError("A correção sobre a recuperação do bilhete divergiu")
        (directory / f"{edition}-apos-192.bps").write_bytes(delta)
        record.update(delta_sha256=sha256(delta).hexdigest(), base_delta_sha256=sha256(updated).hexdigest())
    return record


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--completa",
        action="store_true",
        help="Incluir Steven e a base com recuperação do bilhete do #192",
    )
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = build(args.edition, args.source.read_bytes(), args.completa)
    folder = HERE / "completa" if args.completa else HERE
    expected = json.loads((folder / "validation.json").read_bytes())[args.edition]["rom_sha256"]
    if sha256(result).hexdigest() != expected:
        raise ValueError("Hash de saída divergente.")
    with args.output.open("xb") as output:
        output.write(result)
    print(expected)
