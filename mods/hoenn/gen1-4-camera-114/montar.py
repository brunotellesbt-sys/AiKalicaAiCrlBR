"""Vista do canto sudoeste da foz. Entrada obrigatória do #264."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
from build_gen1_4_good_rod import apply, bps, map_header, pointer, sha

PARENT = json.loads((HERE.parent / "gen1-4-foz/manifest.json").read_bytes())
call = run_path(str(HERE.parent / "gen1-4-foz/hooks.py"))["call"]
SITE, CODE = 0x151786, 0x4F3B50
CONTEXT = bytes.fromhex("5168b142a7dd734392681b185b00985a994b9842ecd1e31f0393f31f0193")


def assemble():
    with TemporaryDirectory() as folder:
        obj = Path(folder) / "canto.o"
        out = obj.with_suffix(".bin")
        subprocess.run(["arm-none-eabi-as", HERE / "canto.s", "-o", obj], check=True)
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def patch(source, ed, code):
    if not __debug__ or sha(source) != PARENT[ed]["rom_sha256"]:
        raise ValueError("Use a foz do #264")
    if len(code) != 64 or source[CODE : CODE + len(code)] != bytes(len(code)):
        raise ValueError("Espaço de código incompatível")
    if source[0x151770:0x15178E] != CONTEXT:
        raise ValueError("Mudou a consulta de metatiles")
    # Verificar a cadeia de origens, os bancos e o limite da área lida.
    banks = source[0x9E8784:0x9E878C]
    for key, size, edge in [
        (0x6008, (7, 31), (1, -1, 92, 69)),
        (0x5C45, (8, 8), (3, 1, 92, 71)),
        (0x5C47, (1, 7), (3, 0, 92, 74)),
        (0x5C4A, (31, 23), None),
    ]:
        head = map_header(source, key)
        layout = pointer(source, head)
        if (
            unpack_from("<II", source, layout) != size
            or source[layout + 16 : layout + 24] != banks
        ):
            raise ValueError("Dimensões ou bancos divergentes")
        if key == 0x6008 and layout != 0x9E8774:
            raise ValueError("Layout do canal inesperado")
        if edge:
            links = pointer(source, head + 12)
            data = pointer(source, links + 4)
            rows = [
                unpack_from("<IiBB", source, data + i * 12)
                for i in range(unpack_from("<I", source, links)[0])
            ]
            if rows.count(edge) != 1:
                raise ValueError("Ligação incompatível")
        else:
            grid = pointer(source, layout + 12)
            if grid != 0x14B44B8 or any(
                unpack_from("<5H", source, grid + 2 * (31 * y + 26)) != (0x1170,) * 5
                for y in range(6)
            ):
                raise ValueError("O canto deve mostrar a água do vizinho")
    result = bytearray(source)
    result[SITE : SITE + 4] = call(CODE, SITE)
    result[CODE : CODE + len(code)] = code
    return bytes(result)


def checked(source, ed, reverse):
    entry = json.loads((HERE / "manifest.json").read_bytes())[ed]
    before, after = entry["parent_sha256"], entry["rom_sha256"]
    if before != PARENT[ed]["rom_sha256"]:
        raise ValueError("Origem inválida")
    if reverse:
        before, after = after, before
    name = ed + ("-volta" if reverse else "")
    delta = (HERE / (name + ".bps")).read_bytes()
    if sha(source) != before or sha(delta) != entry[name + "_sha256"]:
        raise ValueError("Base ou patch incorreto")
    out = apply(delta, source)
    if sha(out) != after or len(out) != len(source):
        raise ValueError("Montagem divergente")
    return out


def install(source, ed):
    return checked(source, ed, False)


def parent(source, ed):
    return checked(source, ed, True)


def build(base, out):
    out.mkdir(exist_ok=False, parents=True)
    code = assemble()
    manifest = {}
    for ed in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
        source = (base / name).read_bytes()
        target = patch(source, ed, code)
        entry = {
            "parent_sha256": sha(source),
            "rom_sha256": sha(target),
            "code_sha256": sha(code),
        }
        for a, b, k in [(source, target, ed), (target, source, ed + "-volta")]:
            delta = bps(a, b)
            if apply(delta, a) != b:
                raise ValueError("Falha no retorno BPS")
            entry[k + "_sha256"] = sha(delta)
            (out / (k + ".bps")).write_bytes(delta)
        manifest[ed] = entry
        (out / name).write_bytes(target)
        print(ed, sha(target), flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    opts = parser.parse_args()
    build(opts.base, opts.out)
