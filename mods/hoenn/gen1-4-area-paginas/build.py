"""Expose every eligible AREA record on the two Gen 1–4 #200 builds."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools/unova"), str(ROOT / "tools/rom_hacks")]
from bps import apply
from remove_hm_walls import bps

PARENTS = json.loads((HERE.parent / "gen1-4-norman/completa/lavaridge.json").read_bytes())
BASE = 0x08000000
SECTIONS = {
    "keys": (0x17A27C, 0x17A2AA),
    "markers": (0x1FF1068, 0x1FF1200),
    "counter": (0x1FF12B8, 0x1FF1340),
    "status": (0x1FF1884, 0x1FF1A00),
}
TABLE = slice(0x90495C, 0x9098B4)
PROMPT = "A Zoom   Cima/Baixo   Pag. "


def digest(data):
    return sha256(data).hexdigest()


def encode(text):
    chars = {" ": 0, "/": 0xBA, ".": 0xAD}
    for start, alphabet in [
        (0xA1, "0123456789"),
        (0xBB, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        (0xD5, "abcdefghijklmnopqrstuvwxyz"),
    ]:
        chars.update({c: start + i for i, c in enumerate(alphabet)})
    return bytes(chars[c] for c in text) + b"\xff"


def compile_sections(prefix="arm-none-eabi-"):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)

        def run(tool, *args):
            return subprocess.check_output([prefix + tool, *args], cwd=tmp, text=True)

        keys = (HERE / "teclas.s").read_text()
        keys += (
            '\n.section .label,"a"\n.global Label\nLabel:\n.byte '
            + ",".join(map(str, encode(PROMPT)))
            + "\n"
        )
        (work / "teclas.s").write_text(keys)
        run(
            "gcc",
            "-mcpu=arm7tdmi",
            "-mthumb",
            "-mthumb-interwork",
            "-mlong-calls",
            "-Os",
            "-ffunction-sections",
            "-std=c11",
            "-ffreestanding",
            "-fno-builtin",
            "-fno-unwind-tables",
            "-Wall",
            "-Werror",
            "-S",
            HERE / "area.c",
            "-o",
            "area.s",
        )
        for name in ("area", "teclas"):
            run("as", "-mcpu=arm7tdmi", name + ".s", "-o", name + ".o")
        run("ld", "-T", HERE / "area.ld", "area.o", "teclas.o", "-o", "area.elf")
        symbols = {
            v[2]: int(v[0], 16)
            for row in run("nm", "-n", "area.elf").splitlines()
            if len(v := row.split()) == 3
        }
        parts = {}
        for key in SECTIONS:
            run("objcopy", "-O", "binary", "-j", "." + key, "area.elf", key + ".bin")
            parts[key] = (work / (key + ".bin")).read_bytes()
        return parts, symbols


def branch(source, target):
    delta = target - BASE - source - 4
    if delta & 1 or not -(1 << 22) <= delta < (1 << 22):
        raise ValueError("Destino fora do alcance de BL")
    return struct.pack("<HH", 0xF000 | ((delta >> 12) & 2047), 0xF800 | ((delta >> 1) & 2047))


def build(edition, source, compiled):
    if digest(source) != PARENTS[edition]:
        raise ValueError("Use a campanha Gen 1–4 do #200 da mesma edição")
    parts, symbols = compiled
    out = bytearray(source)
    for name, (start, end) in SECTIONS.items():
        piece = parts[name]
        if not piece or len(piece) > end - start:
            raise ValueError("Seção fora da reserva " + name)
        if name == "keys":
            if piece[:2] != source[start : start + 2] or (end - start - len(piece)) % 2:
                raise ValueError("Entrada da tela AREA divergente")
            piece += b"\xc0\x46" * ((end - start - len(piece)) // 2)
        elif source[start:end] != b"\xff" * (end - start):
            raise ValueError("Reserva ocupada " + name)
        out[start : start + len(piece)] = piece
    # Grow only the temporary viewer. Preserve the existing first-page loader.
    if source[0x17A0C2:0x17A0C4] != bytes.fromhex("30 20"):
        raise ValueError("Tamanho da janela inesperado")
    out[0x17A0C2] = 52
    for offset, old, gate in [(0x17A342, 0x0817A0F8, "CountGate"), (0x17A530, 0x0824D1CC, "CaptionGate")]:
        if source[offset : offset + 4] != branch(offset, old):
            raise ValueError("Chamada de origem divergente")
        out[offset : offset + 4] = branch(offset, symbols[gate])
    if out[TABLE] != source[TABLE] or len(out) != len(source):
        raise ValueError("A tabela de locais ou o tamanho mudou")
    return bytes(out)


def package(ed, source, compiled, dest):
    target = build(ed, source, compiled)
    patch = bps(source, target)
    if apply(patch, source) != target:
        raise ValueError("BPS divergente")
    (dest / f"{ed}.bps").write_bytes(patch)
    return dict(
        parent_sha256=digest(source),
        rom_sha256=digest(target),
        bps_sha256=digest(patch),
        locations_sha256=digest(target[TABLE]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prefix", default="arm-none-eabi-")
    args = parser.parse_args()
    rom = build(args.edition, args.source.read_bytes(), compile_sections(args.prefix))
    expected = json.loads((HERE / "manifest.json").read_bytes())[args.edition]["rom_sha256"]
    if digest(rom) != expected:
        raise ValueError("Resultado diferente da candidata validada. Confira a versão do compilador.")
    with args.output.open("xb") as fp:
        fp.write(rom)
    print(expected)
