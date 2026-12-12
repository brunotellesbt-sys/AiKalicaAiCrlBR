"""Improve the readability of Lavaridge Gym under its original fog in both Gen 1–4 editions."""

import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "tools/hoenn"),
    str(HERE.parent / "gen1-4-fiery-victory"),
]
from build import header, ptr, rgb555
from build_gen1_4_good_rod import address, apply, bps, sha

EON = HERE.parent / "gen1-4-eon-ticket"
PARENTS = json.loads((EON / "recuperacao.json").read_text())
SECONDARY, PALETTES, BLOCKS = 0x10B8B88, 0x11CCEE4, 0x1122A90
# Indices 1–15. Leave transparent and unrelated entries untouched.
COLORS = {
    6: "100818 403068 - - 100818 202030 383048 483850 500810 801008 b83010 f86808 f0a010 480808 100818",
    7: "100818 - - - 100818 - - - 280818 680818 902020 e83010 - - -",
    8: "100810 f8a010 - - 100008 - - - 700008 c80800 f87800 f8b800 - - -",
}
PODIUM = {0x218 + 8 * y + x: (11 + x, 9 + y) for y in range(2) for x in range(5)}


def build(edition, parent):
    if sha(parent) != PARENTS[edition]["rom_sha256"]:
        raise ValueError(f"Expected the #192 Eon Ticket build for {edition}")
    assert parent.count(address(SECONDARY)) == 2
    for index, table in [(8, PALETTES), (12, BLOCKS)]:
        assert (
            ptr(parent, SECONDARY + index) == table
            and parent.count(address(table)) == 1
        )
    found = {}
    for number in (1, 2):
        room = header(parent, 4, number)
        layout = ptr(parent, room)
        assert parent[room + 22] == 6 and ptr(parent, layout + 20) == SECONDARY
        assert struct.unpack_from("<II", parent, layout) == (17, 19)
        grid = ptr(parent, layout + 12)
        for i, entry in enumerate(struct.unpack_from("<323H", parent, grid)):
            block = entry & 0x3FF
            if block < 512:
                continue
            tiles = struct.unpack_from("<8H", parent, BLOCKS + 16 * (block - 512))
            assert all(tile >> 12 in (0, 6, 7) for tile in tiles)
            if block in PODIUM:
                assert number == 1 and block not in found
                found[block] = (i % 17, i // 17)
    assert found == PODIUM
    rom = bytearray(parent)
    for bank, colors in COLORS.items():
        assert len(colors.split()) == 15
        for i, color in enumerate(colors.split(), 1):
            if color != "-":
                struct.pack_into("<H", rom, PALETTES + 32 * bank + 2 * i, rgb555(color))
    # Only the foreground tiles of the dais switch from bank 6 to 8.
    for block in PODIUM:
        for tile in range(4, 8):
            high = BLOCKS + 16 * (block - 512) + 2 * tile + 1
            assert rom[high] >> 4 == 6
            rom[high] = (rom[high] & 15) | 0x80
    return bytes(rom)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parents", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.parents.resolve():
        parser.error("Choose a separate output directory")
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition, meta in PARENTS.items():
        name = f"Pokemon-Journey-Gen1-4-{edition}"
        birth = (args.parents / (name + ".gba")).read_bytes()
        delta = (EON / f"{edition}-apos-191.bps").read_bytes()
        if sha(birth) != meta["birth_sha256"] or sha(delta) != meta["delta_sha256"]:
            raise ValueError(f"Expected the #191 ROM and #192 patch for {edition}")
        parent = apply(delta, birth)
        target = build(edition, parent)
        patch = bps(parent, target)
        cumulative = bps(birth, target)
        assert apply(patch, parent) == apply(cumulative, birth) == target
        (args.output / (name + ".gba")).write_bytes(target)
        (args.output / f"{edition}-apos-192.bps").write_bytes(patch)
        (args.output / f"{edition}-apos-191.bps").write_bytes(cumulative)
        manifest[edition] = {
            "parent": sha(parent),
            "birth": sha(birth),
            "target": sha(target),
            "bps_192": sha(patch),
            "bps_191": sha(cumulative),
        }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
