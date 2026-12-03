"""Apply an edition-specific BPS or rebuild the harbor lighting adjustment."""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/unova"))
from bps import apply

PREDICATE = bytes.fromhex("0300421e02210020063b914240415a42534118437047c046")
PAYLOAD = 0x1fe8000
ROM_BASE = 0x08000000
MAP_HEADER = 0x02001aa0
# The four inlined reads in OverworldBasic, UpdateAltBgPalettes,
# UpdatePalettesWithTime and UpdateSpritePaletteWithTime, relative to the predicate.
READS = ((-110, "0e4bdb7d", 6), (52, "304ffb7d", 4),
         (262, "174bdb7d", 6), (378, "134bdb7d", 6))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compile_lighting():
    with tempfile.TemporaryDirectory() as temp:
        obj = Path(temp) / "lighting.o"
        elf, binary = obj.with_suffix(".elf"), obj.with_suffix(".bin")
        address = hex(ROM_BASE + PAYLOAD)
        subprocess.run(["arm-none-eabi-as", "-o", obj, HERE / "lighting.S"], check=True)
        subprocess.run(["arm-none-eabi-ld", "-e", address, "-Ttext", address, "-o", elf, obj], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", elf, binary], check=True)
        return binary.read_bytes()


def rebuild(parent):
    if parent.count(PREDICATE) != 1:
        raise ValueError("MapHasNaturalLight signature is not unique")
    entry = parent.index(PREDICATE)
    code = compile_lighting()
    if parent[PAYLOAD:PAYLOAD + len(code)] != bytes([255]) * len(code):
        raise ValueError("ROM area for lighting is occupied")
    result = bytearray(parent)
    result[PAYLOAD:PAYLOAD + len(code)] = code
    is_lit, current_type = struct.unpack_from("<II", code)
    # The public entry jumps to is_lit. The alternate-palette entry at +4
    # also restores gMapHeader in r7. All four inlined reads return their type in r3.
    veneers = struct.pack("<6H3I", 0x4b02, 0x4718, 0x4f02, 0x4b03, 0x4718, 0x46c0,
                          is_lit, MAP_HEADER, current_type)
    result[entry:entry + len(veneers)] = veneers
    for offset, original, destination in READS:
        site = entry + offset
        if parent[site:site + 4] != bytes.fromhex(original):
            raise ValueError(f"Unexpected lighting instruction at {site:#x}")
        delta = entry + destination - (site + 4)
        struct.pack_into("<HH", result, site, 0xf000 | ((delta >> 12) & 0x7ff),
                         0xf800 | ((delta >> 1) & 0x7ff))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path, help="New GBA file")
    parser.add_argument("--rebuild", action="store_true", help="Build from lighting.S with GNU ARM binutils")
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    records = json.loads((HERE / "validation.json").read_bytes())
    key = digest(parent)
    record = next((r for r in records if r["parent_sha256"] == key), None)
    if record is None:
        parser.error("A ROM deve corresponder a uma das bases Gen 1–4 do manifesto")
    if args.rebuild:
        result = rebuild(parent)
    else:
        patch = (HERE / record["patch"]).read_bytes()
        if digest(patch) != record["patch_sha256"]:
            parser.error("SHA-256 do BPS incorreto")
        result = apply(patch, parent)
    if digest(result) != record["rom_sha256"]:
        parser.error("A saída diverge da ROM testada no emulador")
    with args.output.open("xb") as target:
        target.write(result)
    print(record["rom_sha256"], args.output)


if __name__ == "__main__":
    main()
