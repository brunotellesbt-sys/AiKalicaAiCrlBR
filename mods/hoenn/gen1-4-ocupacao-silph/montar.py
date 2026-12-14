"""Mount Saffron and Silph map scripts over the approved #233 pair."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import EventScripts, address, apply, bps, half, map_header, pointer, sha

START = 0x4EF000
LIMIT = 0x4F0000
STREET = 0x250A
LOBBY = 0x232F
MAPS = (STREET, *range(LOBBY, 0x233B))
TEXT = (
    "SILPH is open today.\nThe lobby is down the road.",
    "Looking for SILPH CO.?\nTry the big glass building.",
    "The MART sells supplies\nfor your trip.",
    "I fly here to see the city\nlights with PIDGEOT.",
    "Pidgeot is watching\nthe people go by.",
    "Going south? The road\nleads to VERMILION.",
    "Welcome to SILPH CO.!\nOnly staff may go upstairs.",
)


def compile_code():
    binary = shutil.which("arm-none-eabi-gcc")
    if not binary:
        raise FileNotFoundError("Install arm-none-eabi-gcc to rebuild the native code")
    with TemporaryDirectory() as directory:
        elf = Path(directory) / "silph.elf"
        raw = Path(directory) / "silph.bin"
        subprocess.run(
            [
                binary,
                "-B" + str(Path(binary).parent) + "/",
                "-nostdlib",
                "-mcpu=arm7tdmi",
                "-mthumb",
                "-ffreestanding",
                "-fno-builtin",
                "-Os",
                "-fno-unwind-tables",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-Wl,--build-id=none",
                "-Wl,-T," + str(HERE / "rom.ld"),
                HERE / "ocupacao.c",
                "-o",
                elf,
            ],
            check=True,
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", elf, raw], check=True
        )
        return raw.read_bytes()


def attach(source, code):
    if len(code) <= 0x300 or len(code) > 0x400:
        raise ValueError("Invalid native code size")
    target = bytearray(source)
    out = EventScripts(START + 0x400)
    for i in range(len(TEXT)):
        out.jump("", f"npc{i}")
    for i, text in enumerate(TEXT):
        out.label(f"npc{i}")
        out.jump("0f 00", f"text{i}")
        out.raw("09 02 02")
        out.text(f"text{i}", text)
    out.label("prepare")
    out.jump("23", START + 1)
    out.raw("02")
    out.label("redraw")
    out.jump("23", START + 0x301)
    out.raw("02")
    out.label("early")
    out.raw(half(0x400E, 0x3D15))
    out.jump("", "exit")
    out.raw("00 00")
    out.label("exit")
    out.raw("6a")
    out.message("notice")
    out.raw("39 23 2f ff 08 00 12 00 27 6c 02")
    out.text("notice", "Staff only upstairs.\nPlease return to the lobby.")
    # A save can have Giovanni defeated without taking the 7F detour.
    # Keep the rival's own completion variable and both original approach paths.
    events = pointer(source, map_header(source, 0x2335) + 4)
    coords = pointer(source, events + 12)
    if source[events + 2] != 2:
        raise ValueError("Unexpected 7F triggers")
    for i in range(2):
        slot = coords + 16 * i
        if source[slot : slot + 10] != half(2, 4 + i, 3, 0x415C, 0):
            raise ValueError("Unexpected 7F path")
        target[slot + 12 : slot + 16] = address(out.start + len(out.data))
        out.raw("2b 1b 18")
        out.jump("06 01", "done")
        out.jump("05", pointer(source, slot + 12))
    out.label("done")
    out.raw("02")
    for mid in MAPS:
        h = map_header(source, mid)
        src = pointer(source, h + 8)
        table = {}
        while source[src]:
            kind = source[src]
            if kind not in (1, 3) or kind in table:
                raise ValueError(f"Unexpected map script on {mid:#x}")
            table[kind] = pointer(source, src + 1)
            src += 5
        position = out.start + len(out.data)
        target[h + 8 : h + 12] = address(position)
        # Retain the native loads, door checks, map-name flags and cutscenes.
        table[5] = "prepare"
        if mid in (STREET, LOBBY):
            table[7] = "redraw"
        else:
            table[2] = "early"
        for kind, jump in table.items():
            out.jump(bytes([kind]), jump)
        out.raw("00")
    payload = code.ljust(0x400, b"\x00") + out.resolve()
    if START + len(payload) > LIMIT or any(source[START : START + len(payload)]):
        raise ValueError("Occupied trainer bank range")
    target[START : START + len(payload)] = payload
    return bytes(target)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(patch) != row["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    code = target[START : START + row["code_size"]]
    if (
        sha(code) != row["code_sha256"]
        or sha(target) != row["rom_sha256"]
        or attach(source, code) != target
    ):
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-lavender-lunar" / "manifest.json").read_bytes())
    result = {}
    code = compile_code()
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #233")
        target = attach(source, code)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(
            parent_sha256=sha(source),
            rom_sha256=sha(target),
            bps_sha256=sha(patch),
            code_size=len(code),
            code_sha256=sha(code),
        )
        (out / f"{ed}.bps").write_bytes(patch)
        (out / name).write_bytes(target)
    (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.folder, args.out)
