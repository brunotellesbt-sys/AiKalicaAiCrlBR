"""Retirar os 544 bytes do #379 do banco de tiles secundário. Sem recompilar."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "gen1-4-mochila/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
OLD, NEW, LENGTH = 0x1FDA800, 0x10D680, 0x220
TARGETS = {0x167E38: 0x181, 0x167E40: 0x1BD, 0x167E48: 0x1D7, 0x167E58: 0x1FD}
LITERAL, OFFSET = 0x170, 0x21C


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def patch(data):
    src = json.loads(BASE.read_bytes())
    code = data[OLD:OLD+LENGTH]
    if (sha256(code).hexdigest() != src["codigo_sha256"] or len(code) != src["bytes"]
            or data[NEW-4:NEW] != bytes.fromhex("00 20 70 47") or any(data[NEW:NEW+LENGTH])):
        raise ValueError("Código ou espaço diferente do previsto na realocação da mochila")
    out = bytearray(data)
    out[NEW:NEW+LENGTH] = code
    out[OLD:OLD+LENGTH] = bytes(LENGTH)
    for site, offset in {**TARGETS, NEW+LITERAL: OFFSET}.items():
        if unpack_from("<I", out, site)[0] != 0x08000000 + OLD + offset:
            raise ValueError(f"Referência antiga divergente em {site:#x}")
        pack_into("<I", out, site, 0x08000000 + NEW + offset)
    return bytes(out)


if __name__ == "__main__":
    build = run_path(str(HERE.parents[2] / "tools/hoenn/build_gen1_4_reversible.py"))["build_pair"]
    build(Path(sys.argv[1]), Path(sys.argv[2]), BASE, patch, {})
