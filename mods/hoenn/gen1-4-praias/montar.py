"""Praias de Surf e terminal de Cerulean sobre o par do #290."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools" / folder) for folder in ("porymap", "hoenn")]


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


def tables(entries, folder):
    # Acrescentar só as células visíveis nas faixas dos vizinhos.
    index = json.loads((folder / "journey/origem.json").read_bytes())["mapas"]
    layouts = {
        r["id"]: r for r in json.loads((folder / "data/layouts/layouts.json").read_bytes())["layouts"]
    }
    ids = {}
    for row in (ROOT / "tools/porymap/mapas.tsv").read_text().splitlines()[1:]:
        g, n, _, label = row.split("\t")
        ids[label] = f"{g}.{n}"

    def size(key):
        row = layouts["LAYOUT_J" + str(index[key][1])]
        return row["width"], row["height"]

    records = defaultdict(list)
    for key, cells in entries.items():
        records[key].extend(cells)
        w, h = size(key)
        src = folder / "data/maps" / index[key][0] / "map.json"
        for edge in json.loads(src.read_bytes())["connections"] or []:
            other = ids[edge["map"]]
            dw, dh = size(other)
            off = edge["offset"]
            shift = {"left": (-dw, off), "right": (w, off), "up": (off, -dh), "down": (off, h)}.get(
                edge["direction"]
            )
            if not shift:
                continue
            for x, y, a, b in cells:
                i, j = x - shift[0], y - shift[1]
                if (0 <= i < dw and -7 <= j < dh + 7) or (0 <= j < dh and -7 <= i < dw + 7):
                    records[other].append((i, j, a, b))
    result = bytearray()
    for key, cells in records.items():
        if len({(x, y) for x, y, _, _ in cells}) != len(cells):
            raise ValueError(f"Célula sobreposta em {key}")
        result.extend(pack("<BBH", *map(int, key.split(".")), len(cells)))
        for cell in cells:
            result.extend(pack("<bbHH", *cell))
    return result + b"\xff\xff"


def resume(data, code, table):
    out = bytearray(data)
    # O Continue do #284 roda primeiro e resolve as posições antigas de 93.9.
    # Seu salto final agora chama este lote antes de retornar ao Atlas do #283.
    if data[0x4EF920:0x4EF924] != pack("<I", 0x0846E031):
        raise ValueError("Cadeia de Continue divergente")
    out[0x4EF920:0x4EF924] = pack("<I", 0x0846F401)
    for start, end, body in [(0x46F400, 0x46F800, code), (0x46F800, 0x472000, table)]:
        if len(body) > end - start or any(data[start : start + len(body)]):
            raise ValueError(f"Área ocupada em {start:#x}")
        out[start : start + len(body)] = body
    return bytes(out)


def build(base, folder, output):
    import migrar
    from aplicar_edicoes import patch
    from tempfile import TemporaryDirectory

    source = migrar.pair(base)
    expected = json.loads((HERE.parent / "gen1-4-sem-ledges/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != expected[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Confira a base do PR 290")
    entries = run_path(str(HERE / "oficina.py"))["read"]()
    prepare = run_path(str(HERE / "pecas.py"))["prepare"]
    compile_hook = run_path(str(HERE / "hooks.py"))["compile_hook"]
    code = compile_hook(0x46F800, 0x46E030)
    table = tables(entries, folder)
    with TemporaryDirectory() as tmp:
        ref, rebuilt = (Path(tmp) / p for p in ("base", "leitura"))
        banks = {ed: prepare(raw, entries) for ed, raw in source.items()}
        migrar.export(ref, banks)
        changes = migrar.differences(ref, folder)
        final = {ed: resume(patch(raw, folder, changes), code, table) for ed, raw in banks.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Grade reexportada divergente")
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
