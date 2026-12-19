"""Contorno de Surf sobre o estaleiro de Lavender do PR 298."""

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


def compile_hook():
    from subprocess import run
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp:

        def build(tool, *args):
            run(["arm-none-eabi-" + tool, *args], cwd=tmp, check=True)

        build(
            "gcc",
            "-Os",
            "-mthumb",
            "-mcpu=arm7tdmi",
            "-ffreestanding",
            "-S",
            HERE / "mar.c",
            "-o",
            "mar.s",
        )
        build("as", "mar.s", "-o", "mar.o")
        build("as", HERE / "borda.s", "-o", "borda.o")
        build("ld", "-e", "direct", "-Ttext=0x08477c00", "-o", "mar.elf", "borda.o", "mar.o")
        build("objcopy", "-O", "binary", "-j", ".text", "mar.elf", "mar.bin")
        return (Path(tmp) / "mar.bin").read_bytes()


def tables(entries, game):
    from struct import unpack_from

    ids = {name: k for k, name in game.ids.items()}
    sizes = {k: unpack_from("<II", game.data, game.layouts[lid]) for k, lid in game.lids.items()}
    pairs = {}
    records = bytearray()
    for key, (w, h) in sizes.items():
        # O mapa carregado é quem determina quais faixas vizinhas ficam visíveis.
        cells = {(x, y): (a, b) for x, y, a, b in entries.get(key, ())}
        for edge in game.map(key)["connections"] or []:
            other = ids[edge["map"]]
            dw, dh = sizes[other]
            off = edge["offset"]
            shift = {"left": (-dw, off), "right": (w, off), "up": (off, -dh), "down": (off, h)}.get(
                edge["direction"]
            )
            if not shift:
                continue
            for x, y, a, b in entries.get(other, ()):
                i, j = x + shift[0], y + shift[1]
                if (0 <= i < w and -7 <= j < h + 7) or (0 <= j < h and -7 <= i < w + 7):
                    if cells.setdefault((i, j), (a, b)) != (a, b):
                        raise ValueError(f"Célula sobreposta em {key} {(i,j)}")
        if cells:
            records.extend(pack("<BBH", *key, len(cells)))
            for (x, y), pair in sorted(cells.items()):
                records.extend(pack("<BBB", x + 7, y + 7, pairs.setdefault(pair, len(pairs))))
            if len(cells) % 2:
                records.append(0)
    return pack("<H", len(pairs)) + b"".join(pack("<HH", *p) for p in pairs) + records + b"\xff\xff"


def install_hooks(raw, code, table):
    call = run_path(str(HERE.parent / "gen1-4-repel/montar.py"))["call"]
    data = bytearray(raw)
    for pos, old, new in [
        (0x15170A, bytes.fromhex("137e9568"), call(0x15170A, 0x477C00)),
        (0x151988, call(0x151988, 0x4F3500), call(0x151988, 0x477C10)),
        (0x151834, bytes.fromhex("069877e7"), call(0x151834, 0x477CB0)),
        (0x151B92, bytes.fromhex("0698c8e5"), call(0x151B92, 0x477CB0)),
        (0x151F02, call(0x151F02, 0x151728), call(0x151F02, 0x477CB0)),
        (0x4EF920, pack("<I", 0x0846F401), pack("<I", 0x08477C81)),
    ]:
        if data[pos : pos + 4] != old:
            raise ValueError(f"Desvio anterior divergente em {pos:#x}")
        data[pos : pos + 4] = new
    for start, end, body in [(0x477C00, 0x47BAAC, code), (0x50C400, 0x52441C, table)]:
        if len(body) > end - start or any(data[start : start + len(body)]):
            raise ValueError(f"Área ocupada em {start:#x}")
        data[start : start + len(body)] = body
    return bytes(data)


def build(base, folder, output):
    import migrar
    from campanha import Campaign, terrain
    from aplicar_edicoes import patch
    from tempfile import TemporaryDirectory
    from struct import unpack_from, pack_into

    source = migrar.pair(base)
    expected = json.loads((HERE.parent / "gen1-4-costa-lavender/manifest.json").read_bytes())
    if any(sha256(raw).hexdigest() != expected[ed]["rom_sha256"] for ed, raw in source.items()):
        raise ValueError("Confira a base do PR 298")
    game = Campaign(source["Normal"])
    entries = run_path(str(HERE / "oficina.py"))["entries"]()
    code = compile_hook()
    table = tables(entries, game)
    print("Código e tabela", len(code), len(table))
    paths = set()
    for key, rows in entries.items():
        lid = game.lids[key]
        w, h, before, *_ = terrain(game.data, game.layouts[lid])
        after = bytearray(before)
        for x, y, old, new in rows:
            i = 2 * (x + y * w)
            if not (0 <= x < w and 0 <= y < h) or unpack_from("<H", after, i)[0] != old:
                raise ValueError((key, x, y))
            pack_into("<H", after, i, new)
        path = f"data/layouts/J{lid}/map.bin"
        if (folder / path).read_bytes() != after:
            raise ValueError(f"Grade divergente em {key}")
        paths.add(path)
    with TemporaryDirectory() as tmp:
        ref, rebuilt = (Path(tmp) / p for p in ("base", "leitura"))
        migrar.export(ref, source)
        changes = migrar.differences(ref, folder)
        if changes != paths:
            raise ValueError(f"Alteração fora da grade: {min(changes^paths)}")
        final = {
            ed: install_hooks(patch(raw, folder, changes), code, table) for ed, raw in source.items()
        }
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, folder):
            raise ValueError("Grade reexportada divergente")
        migrar.save_pair(output, source, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
