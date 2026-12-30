"""Substituir só a chamada final do carregador de gráficos nas divisas."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
transform = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))["transform"]
BASE = HERE.parent / "gen1-4-curvas-surf/manifest.json"
# Palavra literal usada por bx r3 no último adaptador, após os casos especiais.
TARGET = 0x477FD0
# Lacuna após as vistas da costa e antes da rotina de Continue em 0x46F400.
CODE, END = 0x46F340, 0x46F400


def install(data, edition):
    return transform(data, edition, False, HERE)


def parent(data, edition):
    return transform(data, edition, True, HERE)


def assemble():
    with TemporaryDirectory() as folder:
        subprocess.run(["arm-none-eabi-as", HERE / "troca.s", "-o", "troca.o"],
                       cwd=folder, check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text",
                        "troca.o", "troca.bin"], cwd=folder, check=True)
        return (Path(folder) / "troca.bin").read_bytes()


def patch(source, code):
    # Os dois bancos de Kanto apontam para os mesmos gráficos e paletas.
    if source[0x10B81E0:0x10B81EC] != source[0x10B8960:0x10B896C]:
        raise ValueError("Rever bancos de Kanto")
    if (source[0x477FBA:0x477FBE] != bytes.fromhex("054b1847")
            or unpack_from("<I", source, TARGET)[0] != 0x08152879
            or source[0x150430:0x150434] != bytes.fromhex("00b51300")):
        raise ValueError("Cadeia de carregamento divergente")
    if not 0 < len(code) <= END - CODE or any(source[CODE:END]):
        raise ValueError("Área de código ocupada")
    data = bytearray(source)
    data[CODE:CODE + len(code)] = code
    pack_into("<I", data, TARGET, 0x08000001 + CODE)
    return bytes(data)


def build(base, out):
    bps = run_path(str(ROOT / "tools/rom_hacks/remove_hm_walls.py"))["bps"]
    apply = run_path(str(ROOT / "tools/unova/bps.py"))["apply"]
    expected = json.loads(BASE.read_bytes())
    code = assemble()
    out.mkdir(parents=True, exist_ok=True)
    meta = {"codigo_sha256": sha256(code).hexdigest(), "bytes": len(code)}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        original = (base / name).read_bytes()
        digest = sha256(original).hexdigest()
        if digest != expected[ed]["rom_sha256"]:
            raise ValueError(f"Usar a base {ed} do #374")
        result = patch(original, code)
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
