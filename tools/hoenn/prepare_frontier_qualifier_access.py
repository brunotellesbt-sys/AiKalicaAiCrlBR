"""Build the first qualifying trip on the two published Gen 1–4 ROMs."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from rom_hacks.remove_hm_walls import bps
from unova.bps import apply

BASE = 0x08000000
GUARD_OFFSET = 0x3E484F
THUNK_OFFSET = 0x1FFFF00
QUALIFIER_OFFSET = 0x3EEE4D
EXPECTED_SHA256 = {
    "Hard": "cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda",
    "Normal": "a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217",
}

# LavenderNetwork_Destination15. The origin check immediately before this
# block remains in place. The three rejections share FrontierLocked.
POSTGAME_GUARDS = bytes.fromhex(
    "47 d7 02 01 00 "
    "21 0d 80 00 00 06 01 c4 4c 3e 08 "
    "2b 5a 0b 06 00 c4 4c 3e 08 "
    "2b d0 01 06 00 c4 4c 3e 08"
)
QUALIFIER_ARRIVAL = bytes.fromhex(
    "23 65 12 17 08 21 0d 80 00 00 06 01 9a f1 3e 08 05 82 ee 3e 08"
)
POSTGAME_BOARDING = bytes.fromhex("0f 00 1c 22 3e 08 09 04 68")
QUALIFIER_MESSAGE = "The QUALIFIER is ready.\nAll aboard for the FRONTIER!"


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def pointer(offset):
    return struct.pack("<I", BASE + offset)


def encode_message(text):
    # The renderer uses the native Gen III character table and line break.
    glyphs = {" ": 0, "!": 0xAB, ".": 0xAD, "\n": 0xFE}
    glyphs.update((letter, 0xBB + i) for i, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    glyphs.update((letter, 0xD5 + i) for i, letter in enumerate("abcdefghijklmnopqrstuvwxyz"))
    return bytes(glyphs[letter] for letter in text) + b"\xff"


def build(source, edition):
    if sha256(source) != EXPECTED_SHA256[edition]:
        raise ValueError(f"Unexpected published Gen 1–4 {edition} ROM")
    guard_end = GUARD_OFFSET + len(POSTGAME_GUARDS)
    arrival_end = QUALIFIER_OFFSET + len(QUALIFIER_ARRIVAL)
    if source[GUARD_OFFSET:guard_end] != POSTGAME_GUARDS:
        raise ValueError("Unexpected Battle Frontier travel guard")
    boarding_end = guard_end + len(POSTGAME_BOARDING)
    if source[guard_end:boarding_end] != POSTGAME_BOARDING:
        raise ValueError("Unexpected Battle Frontier boarding message")
    if source[QUALIFIER_OFFSET:arrival_end] != QUALIFIER_ARRIVAL:
        raise ValueError("Unexpected qualifying scene")

    # callnative JourneyQualifierAvailable
    # goto_if_eq VAR_RESULT, TRUE, QualifierBoard
    # [original ticket, champion and Scott checks]
    # goto LavenderNetwork_FrontierBoard
    condition = QUALIFIER_ARRIVAL[:5] + bytes.fromhex("21 0d 80 01 00 06 01")
    original_path = POSTGAME_GUARDS + b"\x05" + pointer(guard_end)
    qualifier_board = THUNK_OFFSET + len(condition) + 4 + len(original_path)
    message = qualifier_board + len(POSTGAME_BOARDING) + 5
    qualifier_path = (b"\x0f\x00" + pointer(message) + POSTGAME_BOARDING[6:]
                      + b"\x05" + pointer(boarding_end))
    thunk = (condition + pointer(qualifier_board) + original_path + qualifier_path
             + encode_message(QUALIFIER_MESSAGE))
    thunk_end = THUNK_OFFSET + len(thunk)
    if thunk_end > len(source) or source[THUNK_OFFSET:thunk_end] != b"\xff" * len(thunk):
        raise ValueError("Missing ROM padding for the new event")

    result = bytearray(source)
    result[GUARD_OFFSET:GUARD_OFFSET + 5] = b"\x05" + pointer(THUNK_OFFSET)
    result[THUNK_OFFSET:thunk_end] = thunk
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rom-dir", type=Path)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    if options.rom_dir:
        options.rom_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for edition in EXPECTED_SHA256:
        name = f"Pokemon-Journey-Gen1-4-{edition}"
        source = (options.base_dir / f"{name}.gba").read_bytes()
        target = build(source, edition)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"Invalid generated patch for {edition}")
        (options.output / f"{name}.bps").write_bytes(patch)
        if options.rom_dir:
            (options.rom_dir / f"{name}.gba").write_bytes(target)
        manifest[edition] = {
            "source_sha256": sha256(source),
            "rom_sha256": sha256(target),
            "patch_sha256": sha256(patch),
        }
    (options.output / "builds.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
