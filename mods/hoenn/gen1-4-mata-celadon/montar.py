"""Restaurar a borda de mata de Celadon sem alterar as grades ou as conexões."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-patio-celadon"
SITE, CODE = 0x15178A, 0x4F3580
CONTEXT = bytes.fromhex("994b9842ecd1a2f3e3f9f31f0193944b0c931b68")
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]


def transform(source, edition, inverse):
    info = json.loads((HERE / "manifest.json").read_bytes())[edition]
    name = edition + ("-volta" if inverse else "")
    patch = (HERE / (name + ".bps")).read_bytes()
    src, dst = ("rom", "parent") if inverse else ("parent", "rom")
    for data, key in [(source, src), (patch, name)]:
        if sha256(data).hexdigest() != info[key + "_sha256"]:
            raise ValueError(f"Origem divergente em {edition}, {key}")
    out = run_path(str(ROOT / "tools/unova/bps.py"))["apply"](patch, source)
    if sha256(out).hexdigest() != info[dst + "_sha256"]:
        raise ValueError(f"Resultado divergente em {edition}")
    return out


def install(data, edition):
    return transform(data, edition, False)


def parent(data, edition):
    return transform(data, edition, True)


def assemble():
    with TemporaryDirectory() as tmp:
        obj = Path(tmp) / "mata.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "mata.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def patch(data, ed, code):
    parent_meta = json.loads((BASE / "manifest.json").read_bytes())[ed]
    if sha256(data).hexdigest() != parent_meta["rom_sha256"]:
        raise ValueError("Use o par do pátio de Celadon (#286)")
    if data[SITE - 10 : SITE + 10] != CONTEXT or data[
        0x15170A:0x151712
    ] != bytes.fromhex("137e9568002b13d1"):
        raise ValueError(
            "Rever a consulta de borda e a ligação com o canto da Rota 114"
        )
    if not 0 < len(code) <= 0x80 or any(data[CODE : CODE + len(code)]):
        raise ValueError("Área de código ocupada")
    if unpack_from("<III", data, 0x137ED7C) != (60, 40, 0x0937DAB4) or unpack_from(
        "<4H", data, 0x137DAB4
    ) != (28, 29, 20, 21):
        raise ValueError("A borda de Celadon mudou")
    result = bytearray(data)
    result[SITE : SITE + 4] = call(CODE, SITE)
    result[CODE : CODE + len(code)] = code
    return bytes(result)


def build(base, out):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    original = migrar.pair(base)
    code = assemble()
    final = {ed: patch(data, ed, code) for ed, data in original.items()}
    with TemporaryDirectory() as tmp:
        ref, rebuilt = Path(tmp) / "origem", Path(tmp) / "final"
        migrar.export(ref, original)
        migrar.export(rebuilt, final)
        if migrar.differences(ref, rebuilt):
            raise ValueError("A correção de câmera não pode mudar o projeto")
        migrar.save_pair(out, original, final, set(), rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
