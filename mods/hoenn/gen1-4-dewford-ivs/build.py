"""Build the per-stat Dewford IV services on authenticated Gen 1–4 EV counter ROMs."""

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
EV_COUNTER = HERE.parent / "gen1-4-dewford-training/build.py"
MESSAGES = {
    "Supplies": "EV supplies",
    "Training": "Hyper Training",
    "Original": "Restore original IV",
    "Zero": "Set IV to zero",
    "Leave": "Leave",
    "RestorePrompt": "{1}: IV {2} to {3}.\nRestore the original for free?",
    "ZeroPrompt": "{1}: IV {2} to {3}.\nUse one Bottle Cap?",
    "NoChange": "There is nothing to change.",
    "Finished": "Training complete.\nBreeding IVs are unchanged.",
    "BottleDescription": "In Dewford, sets an\nIV to 31 or zero.\nKeeps breeding IVs.",
}


def encode(text):
    chars = {c: 0xBB + i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
    chars.update({c: 0xD5 + i for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")})
    chars.update({str(i): 0xA1 + i for i in range(10)})
    chars.update({" ": 0, ".": 0xAD, "?": 0xAC, ",": 0xB8, ":": 0xF0, "\n": 0xFE})
    for i in (1, 2, 3):
        text = text.replace("{" + str(i) + "}", chr(i))
    out = bytearray()
    for c in text:
        if ord(c) in (1, 2, 3):
            out.extend([0xFD, ord(c) + 1])
        else:
            out.append(chars[c])
    return out + b"\xff"


def assemble(prefix):
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        text = (HERE / "menu.s").read_text()
        for name, value in MESSAGES.items():
            text += f"{name}:\n.byte " + ",".join(map(str, encode(value))) + "\n"
        (tmp / "menu.s").write_text(text)

        def run(name, *args):
            subprocess.run([prefix + name, *args], cwd=tmp, check=True)

        run(
            "gcc",
            "-mcpu=arm7tdmi",
            "-mthumb",
            "-mthumb-interwork",
            "-mlong-calls",
            "-Os",
            "-std=c11",
            "-ffreestanding",
            "-fno-builtin",
            "-fno-unwind-tables",
            "-Wall",
            "-Werror",
            "-S",
            HERE / "service.c",
            "-o",
            "service.s",
        )
        for file in ("service", "menu"):
            run("as", "-mcpu=arm7tdmi", file + ".s", "-o", file + ".o")
        run("ld", "-T", HERE / "overlay.ld", "service.o", "menu.o", "-o", "iv.elf")
        names = subprocess.check_output([prefix + "nm", "-n", "iv.elf"], cwd=tmp, text=True)
        symbols = {v[2]: int(v[0], 16) for line in names.splitlines() if len(v := line.split()) == 3}
        sections = {}
        for name in ("service", "menu"):
            run("objcopy", "-O", "binary", "-j", "." + name, "iv.elf", name + ".bin")
            sections[name] = (tmp / (name + ".bin")).read_bytes()
        return symbols, sections


def branch_link(source, target):
    offset = target - source - 4
    if not -(1 << 22) <= offset < (1 << 22) or offset & 1:
        raise ValueError("Thumb BL out of range")
    return struct.pack("<HH", 0xF000 | ((offset >> 12) & 0x7FF), 0xF800 | ((offset >> 1) & 0x7FF))


def build(parent, prefix="arm-none-eabi-"):
    profiles = json.loads((HERE / "validation.json").read_text())["editions"].values()
    digest = hashlib.sha256(parent).hexdigest()
    current = {p["parent_sha256"]: p["candidate_sha256"] for p in profiles}
    if digest in current:
        expected = current[digest]
        spec = importlib.util.spec_from_file_location("ev_counter", EV_COUNTER)
        ev = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ev)
        parent = ev.install_counter(parent)
    else:
        alternate = {
            a["parent_sha256"]: a["candidate_sha256"]
            for p in profiles
            for a in p["alternate_inputs"].values()
        }
        if digest not in alternate:
            raise ValueError("Use a candidata de Dewford do #170 ou a campanha de Four Island do #175 sobre o terceiro rival")
        expected = alternate[digest]
    symbols, sections = assemble(prefix)
    rom = bytearray(parent)

    def put(at, old, new):
        if len(old) != len(new) or rom[at : at + len(old)] != old:
            raise ValueError(f"Unexpected campaign bytes at {at:#x}")
        rom[at : at + len(old)] = new

    for name, at in [("service", 0x1FD7680), ("menu", 0x1FF1900)]:
        data = sections[name]
        put(at, b"\xff" * len(data), data)

    def far_jump(name):
        return bytes.fromhex("004b1847") + struct.pack("<I", symbols[name] | 1)

    # GetAdjustedIvData and its inlined Summary implementation. Use the former's
    # now-unused tail as an aligned near veneer for the four raw-IV getter sites.
    put(0x1E9A4C, bytes.fromhex("30b50c005a310500"), far_jump("EffectiveIV"))
    veneer = 0x1E9A54
    put(veneer, bytes.fromhex("dbf75afd002807d1"), far_jump("ReadUntrainedIV"))
    put(0x1EA4F4, bytes.fromhex("30b50d005a210400"), far_jump("ExtractIVs"))
    for call, old_target in [
        (0x1C7D6C, 0x1C5210),
        (0x173CE8, 0x1C550C),
        (0x173E4E, 0x1C550C),
        (0x20E8A0, 0x1C550C),
    ]:
        put(call, branch_link(call, old_target), branch_link(call, veneer))
    put(0x3F2BD6, bytes.fromhex("050018ff09"), b"\x05" + struct.pack("<I", symbols["CounterIV"]))
    put(0x895098, bytes.fromhex("12c34008"), struct.pack("<I", symbols["BottleDescription"]))
    if hashlib.sha256(rom).hexdigest() != expected:
        raise ValueError("O resultado difere da ROM validada. Confira a versão da ferramenta ARM.")
    return bytes(rom)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--prefix", default="arm-none-eabi-")
    args = p.parse_args()
    result = build(args.input.read_bytes(), args.prefix)
    with args.output.open("xb") as stream:
        stream.write(result)
    print(hashlib.sha256(result).hexdigest(), args.output)
