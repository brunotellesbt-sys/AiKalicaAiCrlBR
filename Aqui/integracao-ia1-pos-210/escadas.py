"""Aplicar só os vestíbulos do #216 a cópias da campanha do #215."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKS = ROOT / "mods/hoenn"


def read(file):
    return json.loads(file.read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def prepare(source, base, games, output):
    sys.path.insert(0, str(source / "Aqui/provas-gen1-4/ia4/vestibulos"))
    from conferir_bps import apply, check, merge, transform
    from vestibulos import bps
    from verify_gen1_4_atlas_campaign import changed_bytes

    if output.resolve() in {base.resolve(), games.resolve()}:
        raise ValueError("Separe as pastas das ROMs de entrada e de teste")
    output.mkdir(parents=True, exist_ok=True)
    meta = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        old, live = (folder / name for folder in (base, games))
        previous, current = old.read_bytes(), live.read_bytes()
        public = read(PACKS / "gen1-4-fachadas-tutor/manifest.json")[ed]
        assert digest(previous) == public["parent_sha256"] and digest(current) == public["rom_sha256"]
        beach, halls = check(previous, ed)
        # O delta entre as praias e o #215 contém apenas tutor e textos de Pallet.
        result, count = merge(halls, beach, current)
        assert count == 17 + 481 and transform(current) == result
        assert result[0x90495C:0x9098B4] == current[0x90495C:0x9098B4]
        delta = bps(current, result)
        assert apply(delta, current) == result
        meta[ed] = dict(parent_sha256=digest(current), rom_sha256=digest(result),
                        bps_sha256=digest(delta), bytes_changed=len(changed_bytes(current, result)))
        assert meta[ed] == read(HERE / "provas/escadas.json")[ed]["patch"]
        (output / f"{ed}.gba").write_bytes(result)
        (output / f"{ed}.bps").write_bytes(delta)
        print(ed, digest(result))
    (output / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base210", "campaign215", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--source216", type=Path, default=ROOT, help="Checkout que inclui o #216")
    args = parser.parse_args()
    prepare(args.source216.resolve(), args.base210, args.campaign215, args.output)
