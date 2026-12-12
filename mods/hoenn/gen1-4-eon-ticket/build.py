"""Keep the Eon Ticket pending if the native Key Items pocket refuses the gift."""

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

BASE = 0x08000000
START, FALLBACK, OFFER, RECEIPT, END = 0x39186D, 0x391883, 0x39188D, 0x3918BA, 0x3918CC
FULL = 0x38C515  # Existing "Too bad! The BAG is full" dialogue, release, end.
PARENT = json.loads((HERE.parent / "gen1-4-campaign-v11/validation.json").read_text())
ORIGINAL = bytes.fromhex(
    "260d80f701210d80010006018d183908058318390802"
    "cf0f0033dc3808090202"
    "47d8020100210d8001000601831839082ba90b060183183908"
    "0f003ee1380809041a0080d8021a018001000900"
    "29a90b163f4000000f009ce1380809046c02"
)


def pointer(offset):
    return struct.pack("<I", BASE + offset)


def branch(var, value, condition, offset):
    return struct.pack("<BHHBB", 0x21, var, value, 0x06, condition) + pointer(offset)


def build(edition, source):
    if sha256(source).hexdigest() != PARENT[edition]["rom_sha256"]:
        raise ValueError("A entrada precisa ser a edição correspondente da campanha v11 do #188")
    if source[START:END] != ORIGINAL or source[FULL : FULL + 10] != bytes.fromhex("0f00dfcf380809046c02"):
        raise ValueError("Script ou diálogo de bolsa cheia divergente")
    # The three jumps to TryWonderCardScript and the single jump to DistributeEonTicket
    # originate in this block. The seventeen map objects still point to START.
    for target, count in ((START, 17), (FALLBACK, 3), (OFFER, 1)):
        if source.count(pointer(target)) != count:
            raise ValueError(f"Referências divergentes para {target:#x}")
    # ShouldDistributeEonTicket in this build simply returns VarGet(0x403F) != 0.
    # Branching on the variable directly and falling through saves eleven bytes.
    fallback = source[FALLBACK:OFFER]
    dest = END - len(fallback)
    offer = source[OFFER:RECEIPT].replace(pointer(FALLBACK), pointer(dest))
    script = (
        branch(0x403F, 0, 1, dest)  # No distribution pending. Try the regular Wonder Card.
        + offer  # Preserve the ownership/authorization guards, message and Std_ObtainItem.
        + branch(0x800D, 1, 5, FULL)  # VAR_RESULT != 1. Leave the reward pending.
        + source[RECEIPT:END]  # Set the permit and consume the pending gift on success.
        + fallback
    )
    if len(script) != END - START:
        raise ValueError("Tamanho do script divergente")
    return source[:START] + script + source[END:]


def package(edition, source, directory):
    result = build(edition, source)
    patch = bps(source, result)
    if apply(patch, source) != result:
        raise ValueError("O BPS não reproduziu a candidata")
    (directory / f"{edition}.bps").write_bytes(patch)
    return dict(
        parent_sha256=sha256(source).hexdigest(),
        patch_sha256=sha256(patch).hexdigest(),
        rom_sha256=sha256(result).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = build(args.edition, args.source.read_bytes())
    expected = json.loads((HERE / "validation.json").read_text())[args.edition]["rom_sha256"]
    if sha256(result).hexdigest() != expected:
        raise ValueError("A saída diverge da candidata validada")
    with args.output.open("xb") as out:
        out.write(result)
    print(expected)
