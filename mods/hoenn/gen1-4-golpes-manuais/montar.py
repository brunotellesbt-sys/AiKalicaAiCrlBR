"""Apply the #223 creation fix and manual team adjustments after #226."""

import argparse
import json
from pathlib import Path
from runpy import run_path
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

RIVALS = HERE.parent / "gen1-4-rivais-golpes"
INITIAL = HERE.parent / "gen1-4-golpes-iniciais"
HOOK = 0x873DC
START = 0x4E7400
SIZE = 0x400
# Absolute records and zero-based party positions.
EDITS = (
    (2320, 1, 171, (85, 89, 0, 0), (85, 330, 0, 0)),
    (3055, 0, 33, (10, 40, 24, 44), (30, 40, 24, 43)),
    (3055, 1, 30, (30, 40, 24, 43), (10, 40, 24, 44)),
)


def compile_code():
    gcc = Path(shutil.which("arm-none-eabi-gcc") or "arm-none-eabi-gcc")
    with tempfile.TemporaryDirectory() as folder:
        elf, binary = Path(folder) / "moves.elf", Path(folder) / "moves.bin"
        subprocess.run(
            [
                gcc,
                f"-B{gcc.parent}/",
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
                HERE / "manuais.c",
                "-o",
                elf,
            ],
            check=True,
        )
        subprocess.run(["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", elf, binary], check=True)
        return binary.read_bytes()


def attach(source, code):
    if len(source) != 0x2000000 or source[HOOK - 4 : HOOK + 4] != bytes.fromhex("004b184701704e08"):
        raise ValueError("Chamada dos rivais incompatível")
    if not 0 < len(code) <= SIZE or any(source[START : START + SIZE]):
        raise ValueError("Reserva após os rivais indisponível")
    base = run_path(str(INITIAL / "iniciais.py"))["fix"](source)
    buf = bytearray(base)
    for trainer, pos, species, old, new in EDITS:
        team = struct.unpack_from("<I", base, 0x4DBC78 + 52 * trainer + 8)[0] - 0x8000000
        at = team + 36 * pos + 12
        if struct.unpack_from("<5H", base, at) != (*old, species):
            raise ValueError(f"Equipe inesperada em {trainer}/{pos}")
        struct.pack_into("<4H", buf, at, *new)
    struct.pack_into("<I", buf, HOOK, 0x08000001 + START)
    buf[START : START + len(code)] = code
    return bytes(buf)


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
    ref = json.loads((RIVALS / "manifest.json").read_bytes())
    result = {}
    code = compile_code()
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #226")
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
