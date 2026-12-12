"""Recover a v11 Eon Ticket lost before its first presentation at Lilycove."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/rom_hacks"), str(ROOT / "tools/unova")]
from bps import apply
from remove_hm_walls import bps

BIRTH = HERE.parent / "gen1-4-birth-island"
PARENT = json.loads((BIRTH / "manifest.json").read_bytes())
V11 = json.loads((HERE.parent / "gen1-4-campaign-v11/validation.json").read_bytes())
# Unused FF padding between the legacy save hook and the next Atlas routine.
BANK, LIMIT = 0x1FF1340, 0x1FF1400
VISIBLE, TALK = 0x39183F, 0x391874
GRANT, CARD = 0x391891, 0x3918C2
PENDING, RESULT = 0x403F, 0x800D
PERMIT, SHOWN, DEFEATED, CAUGHT = 0xBA9, 0x1AE, 0x1C8, 0x1C9
EON = 728


def pointer(offset):
    return struct.pack("<I", 0x08000000 + offset)


def jump_if(comparison, offset):
    return bytes([6, comparison]) + pointer(offset)


def compare(var, value):
    return struct.pack("<BHH", 0x21, var, value)


def script():
    # Two return values for the original visibility test. No persistent writes.
    no, yes = BANK, BANK + 6
    code = bytearray()
    for value in (0, 1):
        code.extend(struct.pack("<BHHB", 0x16, RESULT, value, 3))
    visibility = BANK + len(code)
    code += compare(PENDING, 0) + jump_if(5, yes)
    for flag, block_when in ((PERMIT, 0), (SHOWN, 1), (DEFEATED, 1), (CAUGHT, 1)):
        code += struct.pack("<BH", 0x2B, flag) + jump_if(block_when, no)
    for op in (0x47, 0x4A):  # checkitem, checkpcitem
        code += struct.pack("<BHH", op, EON, 1) + compare(RESULT, 0) + jump_if(5, no)
    code += b"\x05" + pointer(yes)
    # Recheck eligibility in the dialogue. The attendant may still be visible
    # after the first conversation, or may be present for another Wonder Card.
    retry = BANK + len(code)
    code += b"\x04" + pointer(visibility) + compare(RESULT, 1) + jump_if(1, GRANT)
    code += b"\x05" + pointer(CARD)
    return bytes(code), visibility, retry


def recover(source):
    code, visibility, retry = script()
    if (
        BANK + len(code) > LIMIT
        or source[BANK:LIMIT] != b"\xff" * (LIMIT - BANK)
        or source[VISIBLE : VISIBLE + 5] != bytes.fromhex("26 0d 80 f7 01")
        or source[TALK - 7 : TALK + 4] != compare(PENDING, 0) + jump_if(1, CARD)
        or source[GRANT : GRANT + 8] != bytes.fromhex("0f 00 3e e1 38 08 09 04")
    ):
        raise ValueError("A rotina de distribuição ou a reserva da v11 diverge")
    out = bytearray(source)
    out[BANK : BANK + len(code)] = code
    out[VISIBLE : VISIBLE + 5] = b"\x04" + pointer(visibility)
    out[TALK : TALK + 4] = pointer(retry)
    return bytes(out)


def with_prevention(edition, source):
    """The #190 candidate includes #189. Verify it even when starting from v11."""
    meta = PARENT[edition]
    if sha256(source).hexdigest() == meta["parent"]:
        patch = (BIRTH / f"Pokemon-Journey-Gen1-4-{edition}.bps").read_bytes()
        if sha256(patch).hexdigest() != meta["bps"]:
            raise ValueError("BPS do #190 divergente")
        source = apply(patch, source)
    if sha256(source).hexdigest() != meta["target"]:
        raise ValueError("Use a campanha v11 do #188 ou a candidata do #190 da mesma edição")
    return source


def build(edition, source):
    return recover(with_prevention(edition, source))


def package(edition, public, directory):
    if sha256(public).hexdigest() != V11[edition]["rom_sha256"]:
        raise ValueError("O BPS de recuperação precisa partir da v11")
    current = with_prevention(edition, public)
    target = recover(current)
    patch = bps(public, target)
    delta = bps(current, target)
    if apply(patch, public) != target or apply(delta, current) != target:
        raise ValueError("O BPS não reproduz a candidata")
    (directory / f"{edition}-recuperacao.bps").write_bytes(patch)
    (directory / f"{edition}-apos-191.bps").write_bytes(delta)
    return dict(
        delta_sha256=sha256(delta).hexdigest(),
        parent_sha256=sha256(public).hexdigest(),
        birth_sha256=PARENT[edition]["target"],
        patch_sha256=sha256(patch).hexdigest(),
        rom_sha256=sha256(target).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    result = build(a.edition, a.source.read_bytes())
    expected = json.loads((HERE / "recuperacao.json").read_bytes())[a.edition]["rom_sha256"]
    if sha256(result).hexdigest() != expected:
        raise ValueError("Resultado não corresponde à candidata testada")
    with a.output.open("xb") as f:
        f.write(result)
    print(expected)
