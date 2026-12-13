"""Build both Gen 1–4 patches on #221 or #226 and verify their application."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

AT = 0x1C6D2A
ORIGINAL = "01722d31850d4888ef0d4af0386d0b769ccb4c9ed5ef22d6370fae921257272d"
CODE = bytes.fromhex(
    "05e00021043634884c4519d000e001217388bb4214d8002b04d10029f1d0b388"
    "4b45eed1430008d0190002396a5aa242e7d00029f9d1042843d0ec520130e0e7"
)


def fix(source):
    # Also used to test integration with the other patches. Include the external
    # branch from the existing shift, and all literals in the function guard.
    if len(CODE) != 64 or sha(source[0x1C6CE0:0x1C6E40]) != ORIGINAL:
        raise ValueError("Rotina de criação incompatível")
    return source[:AT] + CODE + source[AT + len(CODE) :]


def install(source, ed):
    """Apply only the verified #226 delta, then compare the whole ROM with the routine edit."""
    folder = HERE / "rivais"
    entry = json.loads((folder / "manifest.json").read_bytes())[ed]
    delta = (folder / f"{ed}.bps").read_bytes()
    if sha(source) != entry["parent_sha256"] or sha(delta) != entry["bps_sha256"]:
        raise ValueError(f"Campanha ou BPS incompatível para {ed}")
    result = apply(delta, source)
    if result != fix(source) or sha(result) != entry["rom_sha256"]:
        raise ValueError(f"Alteração inesperada em {ed}")
    return result


def build(ed, folder, dest, rivals=False):
    pack = "gen1-4-rivais-golpes" if rivals else "gen1-4-escadas-ligas"
    record = json.loads((HERE.parent / pack / "manifest.json").read_bytes())[ed]
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    source = (folder / name).read_bytes()
    if sha(source) != record["rom_sha256"]:
        raise ValueError(f"Base incorreta para {ed}")
    target = fix(source)
    patch = bps(source, target)
    if apply(patch, source) != target:
        raise ValueError(f"Falha ao reaplicar o BPS de {ed}")
    (dest / name).write_bytes(target)
    (dest / f"{ed}.bps").write_bytes(patch)
    return dict(parent_sha256=sha(source), bps_sha256=sha(patch), rom_sha256=sha(target))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("--rivais", action="store_true", help="Usar o #226 em vez do #221")
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    if any(args.out.iterdir()):
        p.error("Use uma pasta vazia")
    result = {ed: build(ed, args.base, args.out, args.rivais) for ed in ("Normal", "Hard")}
    (args.out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
