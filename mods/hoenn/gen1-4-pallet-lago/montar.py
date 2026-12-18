"""Integra o porto de Pallet ao par da abertura (#288)."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from struct import pack, pack_into, unpack_from
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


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


FIELD = run_path(str(HERE / "oficina.py"))
CELLS = FIELD["CELLS"]
BASE = HERE.parent / "gen1-4-margens"
START, LIMIT = 0x4ef900, 0x4f0000
TABLE, ATLAS = 0x4e7920, 0x46e030


def compile_continue():
    with TemporaryDirectory() as temp:
        path = Path(temp)
        copyfile(BASE / "hooks.py", path / "hooks.py")
        copyfile(BASE / "continuar.c", path / "margens.c")
        copyfile(HERE / "continuar.c", path / "continuar.c")
        entries = [f"{{{x},{y},{a},{b}}}" for x, y, a, b in CELLS]
        # O montador das margens exporta somente .text.
        (path / "porto.h").write_text(
            'static const Change porto[] __attribute__((section(".text.porto"))) = {'
            + ",".join(entries) + "};\n"
        )
        code = run_path(str(path / "hooks.py"))["compile_hook"](TABLE, ATLAS)
        if b"".join(pack("<bbHH", *row) for row in CELLS) not in code:
            raise ValueError("Tabela de Pallet ausente do Continue")
        return code


def integrate(data, code):
    hooks = run_path(str(BASE / "hooks.py"))
    previous = hooks["compile_hook"](TABLE, ATLAS)
    if data[0x151292:0x151296] != hooks["call"](START):
        raise ValueError("Entrada de Continue divergente")
    if data[START:LIMIT] != previous.ljust(LIMIT - START, b"\0") or len(code) > LIMIT - START:
        raise ValueError("Reserva das margens ocupada ou insuficiente")
    return data[:START] + code.ljust(LIMIT - START, b"\0") + data[LIMIT:]


def build(base, folder, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from aplicar_edicoes import patch

    pair = migrar.pair(base)
    source = json.loads((HERE.parent / "gen1-4-abertura/manifest.json").read_bytes())
    for ed, data in pair.items():
        if sha256(data).hexdigest() != source[ed]["rom_sha256"]:
            raise ValueError(f"Use a base do #288 para {ed}")
    code = compile_continue()
    print("Continue", len(code), "bytes")
    with TemporaryDirectory() as tmp:
        ref, rebuilt = Path(tmp)/"base", Path(tmp)/"leitura"
        migrar.export(ref, pair)
        changes = migrar.differences(ref, folder)
        if changes != {FIELD["GRID"]}:
            raise ValueError(changes)
        grid = FIELD["GRID"]
        expected = bytearray((ref/grid).read_bytes())
        for x, y, before, after in CELLS:
            at = 2*(y*FIELD["WIDTH"] + x)
            if unpack_from("<H", expected, at)[0] != before:
                raise ValueError(f"Base inesperada em {x},{y}")
            pack_into("<H", expected, at, after)
        if (folder/grid).read_bytes() != expected:
            raise ValueError("A grade deve coincidir com a tabela de Continue")
        final = {ed: integrate(patch(src, folder, changes), code) for ed, src in pair.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("O projeto exportado difere do editor")
        migrar.save_pair(output, pair, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
