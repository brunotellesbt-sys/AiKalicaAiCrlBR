"""Integração das margens depois do Atlas da costa oeste e do porto de Celadon."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# O Atlas do #283 já encadeia o Continue do porto de Celadon.
ATLAS_RESUME = 0x46E030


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


def tables():
    groups = defaultdict(list)
    seen = set()
    for line in (HERE / "grade.tsv").read_text().splitlines()[1:]:
        key, x, y, old, new = line.split()
        group, number = map(int, key.split("."))
        if (key, x, y) in seen:
            raise ValueError(line)
        seen.add((key, x, y))
        groups[group, number].append(pack("<bbHH", int(x), int(y), int(old,16), int(new,16)))
    first, second = bytearray(), bytearray()
    for (group, number), rows in groups.items():
        table = first if group == 0 else second
        table.extend(pack("<BBH", group, number, len(rows)))
        table.extend(b"".join(rows))
    return first + b"\xff\xff", second + b"\xff\xff"


def continue_patch(source, code):
    call = run_path(str(HERE / "hooks.py"))["call"]
    data = bytearray(source)
    if data[0x151292:0x151296] != call(ATLAS_RESUME):
        raise ValueError("Conferir a cadeia de Continue do Atlas da costa oeste")
    data[0x151292:0x151296] = call(0x4ef900)
    first, second = tables()
    for start, end, body in [(0x4ef900, 0x4f0000, code),
                             (0x4e7920, 0x4e8000, first),
                             (0x4eca40, 0x4ed000, second)]:
        if len(body) > end-start or any(data[start:start+len(body)]):
            raise ValueError(f"Área ocupada em {start:#x} ({len(body)} bytes)")
        data[start:start+len(body)] = body
    return bytes(data)


def build(base, project, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from aplicar_edicoes import patch
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile

    source = migrar.pair(base)
    code = run_path(str(HERE / "hooks.py"))["compile_hook"](0x4e7920, ATLAS_RESUME)
    with TemporaryDirectory() as tmp:
        ref, rebuilt, folder = (Path(tmp)/p for p in ("base", "leitura", "edicao"))
        with ZipFile(project) as z:
            z.extractall(folder)
        migrar.export(ref, source)
        changes = migrar.differences(ref, folder)
        final = {ed: continue_patch(patch(data, folder, changes), code)
                 for ed, data in source.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Grade reexportada divergente")
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
