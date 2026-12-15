"""Build native Tower and Four Island events on the #248 pair."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import EventScripts, address, apply, bps, half, map_header, pointer, sha

START = 0x4EF800
LIMIT = 0x4F0000
TOWER = 0x2359
FOUR = 0x250F
MARK = 0x3D16
TEMP = 0x400E
VISIT = 0x4186


def attach(source):
    target = bytearray(source)
    out = EventScripts(START)
    tower = map_header(source, TOWER)
    four = map_header(source, FOUR)
    events = pointer(source, tower + 4)
    coords = pointer(source, events + 12)
    table = pointer(source, four + 8)
    if (
        source[pointer(source, tower + 8)] != 0
        or source[events + 2] != 2
        or source[table : table + 11] != bytes.fromhex("03 7e 50 34 08 02 a7 50 34 08 00")
    ):
        raise ValueError("Unexpected native map scripts")
    out.label("end")
    out.raw("02")
    out.label("hide")
    out.raw("29 2e 18 02")  # Native Tower object flag, distinct from battle completion.
    out.label("resume")
    out.eq(TEMP, MARK, "end")  # Let native choreography finish after returning from combat.
    out.raw("29 2e 18 53 01 00 02")  # Remove the passive object from older batteries.
    target[tower + 8 : tower + 12] = address(START + len(out.data))
    out.jump("03", "hide")
    out.jump("07", "resume")
    out.raw("00")
    for i, (x, y) in enumerate(((17, 5), (16, 6))):
        slot = coords + 16 * i
        if (
            source[slot : slot + 10] != half(x, y, 3, 0x415D, 0)
            or pointer(source, slot + 12) != 0x337420 + 12 * i
        ):
            raise ValueError("Unexpected approach in the Tower")
        target[slot + 12 : slot + 16] = address(START + len(out.data))
        out.raw("16")
        out.raw(half(TEMP, MARK))
        out.raw("2a 2e 18 55 01 00")  # Clear local hide flag and add one rival.
        out.jump("05", pointer(source, slot + 12))

    # At the west surf edge, the dock and the inland entrance, the actor at
    # (8,25) is outside the camera. Keep the original named dialogue as a call.
    out.label("island-hide")
    out.raw("29 31 19 02")
    out.label("island-resume")
    out.raw("29 31 19 53 0a 00 02")
    out.label("call")
    out.raw("6a")
    out.jump("df", 0x345376)  # Native PokéNav widget with its own wait and sound.
    out.raw("66 68")
    out.jump("04", 0x1FFFF00)  # #175 keeps the player in place at the west edge.
    out.raw("51 00 00 16")
    out.raw(half(VISIT, 1))
    out.raw("6c 02")
    out.label("first")
    out.raw(half(VISIT, 0))
    out.jump("", "call")
    out.raw("00 00")
    target[four + 8 : four + 12] = address(START + len(out.data))
    out.jump("03", pointer(source, table + 1))  # Original daycare and map transition.
    out.jump("05", "island-hide")
    out.jump("07", "island-resume")
    out.jump("02", "first")
    out.raw("00")
    patch = out.resolve()
    if START + len(patch) > LIMIT or any(source[START : START + len(patch)]):
        raise ValueError("No space for the rival scripts")
    target[START : START + len(patch)] = patch
    return bytes(target)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Invalid #248 input or patch for {ed}")
    target = apply(patch, source)
    if sha(target) != row["rom_sha256"] or attach(source) != target:
        raise ValueError(f"Invalid script overlay for {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-pallet-rota115" / "manifest.json").read_bytes())
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #248")
        target = attach(source)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(parent_sha256=sha(source), rom_sha256=sha(target), bps_sha256=sha(patch))
        (out / f"{ed}.bps").write_bytes(patch)
        (out / name).write_bytes(target)
    (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.folder, args.out)
