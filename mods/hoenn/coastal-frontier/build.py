"""Reproduce the IA 3 coastal candidate on the Frontier + Pokédex Gen 1–4 build."""
import argparse
import hashlib
import importlib.util
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/unova"))
from bps import apply

DATA_DELTA = 0x58
GROUP_TABLE = 0x1516b80
# Map group, number and layout in the original coastal-camera build.
MAPS = (
    (91, 82, 0x149f658), (91, 60, 0x149ec94),
    (94, 54, 0x14d63d8), (94, 61, 0x14d7320),
    (94, 62, 0x14d73c4), (94, 74, 0x14d97b0),
    (37, 30, 0x138a9d4), (90, 53, 0x1486a58),
    (90, 91, 0x14908ac), (90, 81, 0x14905ec),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def layer(name):
    path = HERE.parent / name / "build.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_layouts(rom, group_table=GROUP_TABLE, data_delta=DATA_DELTA):
    def pointer(offset):
        return struct.unpack_from("<I", rom, offset)[0] - 0x08000000

    for group, number, original in MAPS:
        group_maps = pointer(group_table + group * 4)
        header = pointer(group_maps + number * 4)
        if pointer(header) != original + data_delta:
            raise ValueError(f"Layout incorreto no mapa {group}.{number}")


def verify_atlas(rom, offset_delta=0):
    parent = json.loads((HERE.parent / "frontier-dex-habitats/validation.json").read_bytes())
    reference = json.loads((HERE.parent / "atlas-route-pruning/validation.json").read_bytes())
    for name, offset in parent["atlas_offsets"].items():
        offset += offset_delta
        span = reference["compiled_ranges"][name]
        if digest(rom[offset:offset + span["size"]]) != span["sha256"]:
            raise ValueError(f"Intervalo do Atlas divergente: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path, help="Gen 1–4 Normal ou Hard do PR #143")
    parser.add_argument("output", type=Path, help="novo arquivo GBA")
    parser.add_argument("--rebuild", action="store_true", help="montar o renderizador e o ajuste de iluminação")
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    manifest = json.loads((HERE / "validation.json").read_bytes())
    parent_hash = digest(parent)
    record = next((e for e in manifest["editions"].values() if e["parent_sha256"] == parent_hash), None)
    if record is None:
        parser.error("O SHA-256 de entrada deve corresponder à camada frontier-dex-habitats")
    check_layouts(parent)
    if args.rebuild:
        candidate = layer("coastal-camera").rebuild(parent, data_delta=DATA_DELTA)
        result = layer("harbor-light").rebuild(candidate)
    else:
        patch = (HERE / record["patch"]).read_bytes()
        if digest(patch) != record["patch_sha256"]:
            parser.error("SHA-256 do BPS incorreto")
        result = apply(patch, parent)
    if digest(result) != record["rom_sha256"]:
        parser.error("A saída diverge da ROM testada")
    verify_atlas(result)
    with args.output.open("xb") as target:
        target.write(result)
    print(record["rom_sha256"], args.output)


if __name__ == "__main__":
    main()
