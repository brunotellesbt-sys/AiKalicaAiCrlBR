"""Camada reversível da mochila nas duas edições Gen 1–4."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import shutil
from struct import pack, unpack_from
from subprocess import check_output, run
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-cameras-376/manifest.json"
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
CODE, END = 0x1FDA800, 0x1FDBE00
# A antiga função GetFreeSpaceForItemInBag cede o próprio espaço aos saltos
# longos. Não tocar no início de CheckBagHasSpace nem na bolsa da Pirâmide.
BRIDGE, LIMIT = 0x167E34, 0x167F60


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def compile_code():
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        elf = tmp / "mochila.elf"
        gcc = Path(shutil.which("arm-none-eabi-gcc") or "arm-none-eabi-gcc")
        run([gcc, f"-B{gcc.parent}/", "-nostdlib", "-mcpu=arm7tdmi", "-mthumb", "-Os",
             "-ffreestanding", "-Wall", "-Wextra", "-Werror", "-Wl,--build-id=none",
             "-Wl,-T," + str(HERE / "rom.ld"), HERE / "mochila.c", "-o", elf], check=True)
        run(["arm-none-eabi-objcopy", "-j", ".text", "-O", "binary", elf, tmp / "code.bin"], check=True)
        symbols = {name: int(addr, 16) | 1 for addr, kind, name in
                   (row.split() for row in check_output(["arm-none-eabi-nm", elf], text=True).splitlines())
                   if kind == "T"}
        return (tmp / "code.bin").read_bytes(), symbols


def call(site, target):
    delta = target - site - 4
    if not -0x400000 <= delta < 0x400000 or delta % 2:
        raise ValueError("Chamada Thumb fora de alcance")
    return pack("<HH", 0xF000 | (delta >> 12 & 2047), 0xF800 | (delta >> 1 & 2047))


def patch(source, code, symbols):
    data = bytearray(source)
    if not 0 < len(code) <= END - CODE or any(data[CODE:END]):
        raise ValueError("Reserva indisponível")
    pockets = [source[0x8937BA + i*48] >> 3 for i in range(1, 876)
               if unpack_from("<I", source, 0x8937B0 + i*48)[0]]
    if [pockets.count(i) for i in range(5)] != [596, 28, 104, 68, 75]:
        raise ValueError("Recalcular o espaço livre de cada bolso para este catálogo")
    data[CODE:CODE+len(code)] = code
    bridges = bytearray()
    targets = {}

    def bridge(name):
        targets[name] = BRIDGE + len(bridges)
        bridges.extend(bytes.fromhex("004b1847") + pack("<I", symbols[name]))  # ldr r3, bx r3

    bridge("space")
    bridge("add")
    bridge("selection")
    # O quarto argumento de quantity já está em r3. Usar ip para o destino.
    targets["quantity"] = BRIDGE + len(bridges)
    bridges.extend(bytes.fromhex("08b4024b9c4608bc6047c046") + pack("<I", symbols["quantity"]))
    if BRIDGE + len(bridges) > LIMIT:
        raise ValueError("Adaptadores excedem a rotina substituída")
    data[BRIDGE:BRIDGE+len(bridges)] = bridges

    def replace(at, before, after):
        if len(before) != len(after) or source[at:at+len(before)] != before:
            raise ValueError(f"Código divergente em {at:#x}")
        data[at:at+len(after)] = after

    for site, old, name in [(0x1686F4, 0x1677A8, "add"),
                            (0x16CDEE, 0x167720, "selection"), (0x16CF8E, 0x167720, "selection"),
                            (0x169E9E, 0x21FA74, "quantity"), (0x212A98, 0x21FA74, "quantity")]:
        replace(site, call(site, old), call(site, targets[name]))
    return bytes(data)


def build(base, out):
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    expected = json.loads(BASE.read_bytes())
    code, symbols = compile_code()
    out.mkdir(parents=True, exist_ok=True)
    meta = {"codigo_sha256": sha256(code).hexdigest(), "bytes": len(code)}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        original = (base / name).read_bytes()
        digest = sha256(original).hexdigest()
        if digest != expected[ed]["rom_sha256"]:
            raise ValueError(f"Usar a base {ed} do #378")
        result = patch(original, code, symbols)
        (out / name).write_bytes(result)
        row = meta[ed] = {"parent_sha256": digest, "rom_sha256": sha256(result).hexdigest()}
        for suffix, old, new in [("", original, result), ("-volta", result, original)]:
            blob = bps(old, new)
            if apply(blob, old) != new:
                raise ValueError("Patch divergente")
            (out / (ed + suffix + ".bps")).write_bytes(blob)
            row[ed + suffix + "_sha256"] = sha256(blob).hexdigest()
        print(ed, row["rom_sha256"])
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
