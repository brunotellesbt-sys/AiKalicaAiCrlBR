"""Extend the manual trainer selector on the two Gen 1–4 Tower and Four Island builds."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, sha

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "gen1-4-rival-torre/manifest.json"
BEFORE = HERE.parent / "gen1-4-golpes-manuais/manifest.json"
HOOK = 0x873DC
PREVIOUS = 0x4E7400
START = 0x4E7604
LIMIT = 0x4E7800
TEAM = 0x4DBC78 + 52 * 3358


def assemble():
    with TemporaryDirectory() as folder:
        obj, binary = Path(folder) / "nicolas.o", Path(folder) / "nicolas.bin"
        subprocess.run(
            ["arm-none-eabi-as", "-mcpu=arm7tdmi", "-o", obj, HERE / "nicolas.s"], check=True
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, binary], check=True
        )
        return binary.read_bytes()


def pointer(offset):
    return struct.pack("<I", 0x08000001 + offset)


def transform(source, code, ed):
    if len(source) != 0x2000000 or source[HOOK - 4 : HOOK + 4] != bytes.fromhex("004b1847") + pointer(
        PREVIOUS
    ):
        raise ValueError("Entrada incompatível com o seletor de treinadores do #230")
    if sha(source[PREVIOUS:START]) != json.loads(BEFORE.read_bytes())[ed]["code_sha256"]:
        raise ValueError("Seletor do #230 modificado")
    if not code or len(code) > LIMIT - START or any(source[START:LIMIT]):
        raise ValueError("Espaço indisponível após o seletor")
    team = struct.unpack_from("<I", source, TEAM + 8)[0] - 0x08000000
    if team != 0x543808 or [
        struct.unpack_from("<5H", source, team + i * 36 + 12) for i in range(2)
    ] != [(75, 51, 78, 35, 71), (75, 51, 79, 21, 71)]:
        raise ValueError("Equipe de Nicolas diferente do registro 3358")
    buf = bytearray(source)
    buf[HOOK : HOOK + 4] = pointer(START)
    buf[START : START + len(code)] = code
    return bytes(buf)


def install(source, ed):
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    delta = (HERE / f"{ed}.bps").read_bytes()
    if sha(source) != row["parent_sha256"] or sha(delta) != row["bps_sha256"]:
        raise ValueError(f"Entrada ou BPS incorreto em {ed}")
    result = apply(delta, source)
    code = result[START : START + row["code_size"]]
    if (
        sha(code) != row["code_sha256"]
        or sha(result) != row["rom_sha256"]
        or transform(source, code, ed) != result
    ):
        raise ValueError(f"Falha na montagem de {ed}")
    return result


def parent(raw, ed):
    """Recover the exact Tower build for the previous layer's regression tests."""
    row = json.loads((HERE / "manifest.json").read_bytes())[ed]
    if sha(raw) != row["rom_sha256"]:
        raise ValueError(f"Par de Nicolas incorreto em {ed}")
    source = bytearray(raw)
    source[HOOK : HOOK + 4] = pointer(PREVIOUS)
    source[START : START + row["code_size"]] = bytes(row["code_size"])
    if sha(source) != row["parent_sha256"]:
        raise ValueError(f"Falha ao recuperar o par do #252 em {ed}")
    return bytes(source)


def build(folder, output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use uma pasta de saída vazia")
    code = assemble()
    base = json.loads(PARENT.read_bytes())
    rows = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (folder / name).read_bytes()
        if sha(source) != base[ed]["rom_sha256"]:
            raise ValueError(f"Use o par do #252 para {ed}")
        result = transform(source, code, ed)
        delta = bps(source, result)
        if apply(delta, source) != result:
            raise ValueError(f"Falha no BPS de {ed}")
        rows[ed] = dict(
            parent_sha256=sha(source),
            rom_sha256=sha(result),
            bps_sha256=sha(delta),
            code_sha256=sha(code),
            code_size=len(code),
        )
        (output / name).write_bytes(result)
        (output / f"{ed}.bps").write_bytes(delta)
    (output / "manifest.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.folder, args.output)
