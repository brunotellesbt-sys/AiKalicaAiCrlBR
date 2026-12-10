"""Add the Dewford EV counter to an authenticated Gen 1–4 campaign cartridge."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
BASE = 0x08000000
TRAINER = 0x3F2BD6
COUNTER = 0x1FF1800
PARENT = HERE.parent / "gen1-4-atlas-campaign/validation.json"


def build(parent):
    digests = {r["rom_sha256"] for r in json.loads(PARENT.read_text())["editions"].values()}
    if hashlib.sha256(parent).hexdigest() not in digests:
        raise ValueError("Use a campanha Gen 1–4 Normal ou Hard do PR #161")
    # Load the same English text encoder as the installed Porygon chapter.
    spec = importlib.util.spec_from_file_location("chapter", HERE.parent / "porygon-prayer/build.py")
    chapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chapter)
    source = (HERE / "counter.s").read_text()
    for label, text in [("Supplies", "EV supplies"), ("Training", "Hyper Training"), ("Leave", "Leave")]:
        source += f"{label}:\n.byte " + ",".join(map(str, chapter.encode_text(text))) + "\n"
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        (tmp / "counter.s").write_text(source)
        for cmd in (
            ["as", "counter.s", "-o", "counter.o"],
            ["ld", "-e", "Counter", "-Ttext", hex(BASE + COUNTER), "counter.o", "-o", "counter.elf"],
            ["objcopy", "-j", ".text", "-O", "binary", "counter.elf", "counter.bin"],
        ):
            subprocess.run(cmd, cwd=tmp, check=True)
        code = (tmp / "counter.bin").read_bytes()
    # Redirect the script entry itself. Saved object templates may still point to that entry.
    hook = b"\x05" + struct.pack("<I", BASE + COUNTER)
    if parent[TRAINER : TRAINER + 10] != bytes.fromhex("6a5a0f007a2d3f080904"):
        raise ValueError("Unexpected Hyper Training script")
    if COUNTER + len(code) > 0x1FF2000 or parent[COUNTER : COUNTER + len(code)] != b"\xff" * len(code):
        raise ValueError("EV counter allocation unavailable")
    rom = bytearray(parent)
    rom[TRAINER : TRAINER + len(hook)] = hook
    rom[COUNTER : COUNTER + len(code)] = code
    return bytes(rom)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rom = build(args.parent.read_bytes())
    with args.output.open("xb") as out:
        out.write(rom)
    print(hashlib.sha256(rom).hexdigest(), args.output)
