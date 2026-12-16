"""Reduzir o braço norte de Lavender Port de 28 para 14 casas nas duas edições."""

import argparse
import json
import struct
import subprocess
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FACADE = run_path(str(HERE.parent / "gen1-4-fachadas/fachadas.py"))
HOOK, call, apply, bps = (FACADE[k] for k in ("HOOK", "call", "apply", "bps"))
from build_gen1_4_good_rod import map_header, pointer, sha

ENTRY, LIMIT, PREVIOUS = 0x4F3600, 0x4F3700, 0x4E7800
PORT, DECK, WATER = 0x4C11, 0x32F3, 0x112B
TIP, JUNCTION = 14, 28
COLUMNS = range(4, 7)


def code():
    with TemporaryDirectory() as temp:
        obj = Path(temp) / "continue.o"
        binary = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", "-o", obj, HERE / "continue.s"], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary],
            check=True,
        )
        return binary.read_bytes()


def grid(data):
    layout = pointer(data, map_header(data, PORT))
    if struct.unpack_from("<II", data, layout) != (64, 60):
        raise ValueError("Layout de Lavender Port divergente")
    return pointer(data, layout + 12)


def attach(source, routine):
    if source[HOOK : HOOK + 4] != call(PREVIOUS):
        raise ValueError("Entrada do Continue divergente")
    if not routine or len(routine) > LIMIT - ENTRY or any(source[ENTRY:LIMIT]):
        raise ValueError("Reserva do Continue indisponível")
    start = grid(source)
    result = bytearray(source)
    for y in range(JUNCTION):
        row = start + 2 * (64 * y + 4)
        if struct.unpack_from("<3H", source, row) != (DECK,) * 3:
            raise ValueError(f"Madeira divergente na linha {y}")
        if y < TIP:
            if struct.unpack_from("<5H", source, row - 2) != (
                WATER,
                DECK,
                DECK,
                DECK,
                WATER,
            ):
                raise ValueError(f"Água lateral divergente na linha {y}")
            struct.pack_into("<3H", result, row, WATER, WATER, WATER)
    result[HOOK : HOOK + 4] = call(ENTRY)
    result[ENTRY : ENTRY + len(routine)] = routine
    return bytes(result)


def install(source, ed):
    data = json.loads((HERE / "manifest.json").read_bytes())[ed]
    patch = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != data["parent_sha256"] or sha(patch) != data["bps_sha256"]:
        raise ValueError(f"Base ou BPS incorreto em {ed}")
    target = apply(patch, source)
    routine = target[ENTRY : ENTRY + data["code_size"]]
    if (
        sha(target) != data["rom_sha256"]
        or sha(routine) != data["code_sha256"]
        or attach(source, routine) != target
    ):
        raise ValueError(f"Montagem divergente em {ed}")
    return target


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Escolha uma pasta de saída vazia")
    ref = json.loads((HERE.parent / "gen1-4-fallarbor/manifest.json").read_bytes())
    routine = code()
    result = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != ref[ed]["rom_sha256"]:
            raise ValueError(f"Use o arquivo de {ed} do #254")
        target = attach(source, routine)
        patch = bps(source, target)
        if apply(patch, source) != target:
            raise ValueError(f"BPS divergente em {ed}")
        result[ed] = dict(
            parent_sha256=sha(source),
            rom_sha256=sha(target),
            bps_sha256=sha(patch),
            code_size=len(routine),
            code_sha256=sha(routine),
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
