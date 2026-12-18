"""Pátio e rochas do porto de Celadon. Recriar o par a partir das margens do #284."""

from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from shutil import copyfile
from struct import pack_into, unpack_from
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "gen1-4-margens"
BANK = 0x4E6584
OLD_ATTRS, NEW_ATTRS = 0x9E8380, 0x9E8640
FIRST = 0x2A2
SAND = (0x35D6, 0x351D)
ROCK = (0x1CB, 0x1CC, 0x1D3, 0x1D4)
CITY = [
    (44 + i, 32, 0x3166, word)
    for i, word in enumerate((0x3176, 0x319D, 0x316E, 0x319E, 0x3176))
]
PORT = [(13, 1, 0x316E, 0x3195), (15, 1, 0x316E, 0x3196)] + [
    (x + i % 2, 12 + i // 2, SAND[i // 2], 0x3400 | (FIRST + i))
    for x in (6, 30)
    for i in range(4)
]
MAPS = {487: ("CeladonCity_Frlg", CITY), 1836: ("JourneyCeladonChannel", PORT)}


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


def prepare(source, edition):
    """Acrescentar quatro metatiles locais, conservando os dois tipos de areia."""
    meta = json.loads((BASE / "manifest.json").read_bytes())[edition]
    if sha256(source).hexdigest() != meta["rom_sha256"]:
        raise ValueError("Entrada diferente da montagem das margens")

    def ptr(at):
        return unpack_from("<I", source, at)[0] - 0x08000000

    primary = 0x10B81E0
    blocks, attrs = ptr(primary + 12), ptr(primary + 16)
    if (ptr(BANK + 12), ptr(BANK + 16)) != (0x9E8160, OLD_ATTRS):
        raise ValueError("Banco do porto divergente")
    table = bytearray(source[OLD_ATTRS : OLD_ATTRS + 4 * (FIRST - 640)])
    data = bytearray(source)
    for i, donor in enumerate(ROCK):
        sand = SAND[i // 2] & 1023
        block = list(unpack_from("<8H", source, blocks + 16 * sand))
        # Somente os quatro quadrantes da pedra do farol, sem ondas nem espuma.
        slot = 7 - i
        block[slot] = unpack_from("<8H", source, blocks + 16 * donor)[slot]
        pack_into("<8H", data, OLD_ATTRS + 16 * i, *block)
        table.extend(source[attrs + 4 * sand : attrs + 4 * sand + 4])

    # A paleta termina em 0x9E8640. Só ocupar o trecho já duplicado do GPS.
    old = 0x4E24C8 + NEW_ATTRS - 0x9E6FE8
    end = NEW_ATTRS + len(table)
    if end > 0x9E8700 or source[NEW_ATTRS:end] != source[old : old + len(table)]:
        raise ValueError("Área de atributos ocupada")
    data[NEW_ATTRS:end] = table
    pack_into("<I", data, BANK + 16, 0x08000000 + NEW_ATTRS)

    # O exportador detecta o tamanho do banco pelo maior ID em uso.
    # Pré-carregar o último quadrante só na cópia de trabalho da oficina.
    x, y, before, after = PORT[-1]
    at = 0x4DD74C + 2 * (52 * y + x)
    if unpack_from("<H", source, at)[0] != before:
        raise ValueError("Margem leste inesperada")
    pack_into("<H", data, at, after)
    return bytes(data)


def edit(project, lid, name, rows):
    from testar import execute

    script = run_path(str(BASE / "oficina.py"))["SCRIPT"]
    cfg = project / "porymap.user.cfg"
    original = cfg.read_bytes()
    js = project / "patio.js"
    try:
        cfg.write_text(
            f"recent_map_or_layout={name}\nuse_encounter_json=1\ncustom_scripts=patio.js:1\n"
        )
        js.write_text(script % (json.dumps(name), json.dumps(rows)))
        with TemporaryDirectory() as folder:
            execute("porymap", Path(folder), project, "EDICAO_OK")
            log = (Path(folder) / "log").read_text()
    finally:
        cfg.write_bytes(original)
        js.unlink(missing_ok=True)
    result = [tuple(map(int, q)) for q in re.findall(r"CELULA (\d+) (\d+) (\d+)", log)]
    if result != [(x, y, b) for x, y, a, b in rows]:
        raise ValueError(f"Leitura divergente no Porymap em {name}")
    grid = project / f"data/layouts/J{lid}/map.bin"
    data = bytearray(grid.read_bytes())
    width = 60 if lid == 487 else 52
    for x, y, value in result:
        pack_into("<H", data, 2 * (x + y * width), value)
    grid.write_bytes(data)
    print(name, result, flush=True)


def build(base, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar
    from aplicar_edicoes import patch

    original = migrar.pair(base)
    expanded = {ed: prepare(data, ed) for ed, data in original.items()}
    with TemporaryDirectory() as tmp:
        ref, project, rebuilt = (Path(tmp) / p for p in ("origem", "edicao", "leitura"))
        migrar.export(ref, original)
        migrar.export(project, expanded)
        # As 15 edições começam com os valores originais no Porymap.
        channel = "data/layouts/J1836/map.bin"
        copyfile(ref / channel, project / channel)
        for lid, (name, rows) in MAPS.items():
            edit(project, lid, name, rows)
        changes = migrar.differences(ref, project)
        grids = {f"data/layouts/J{lid}/map.bin" for lid in MAPS}
        bank = "data/tilesets/secondary/s10b81e0x04e6584/"
        if changes != grids | {
            bank + "metatiles.bin",
            bank + "metatile_attributes.bin",
        }:
            raise ValueError(changes)
        final = {ed: patch(data, project, grids) for ed, data in expanded.items()}
        migrar.export(rebuilt, final)
        if migrar.differences(rebuilt, project):
            raise ValueError("A leitura das duas ROMs diverge do Porymap")
        migrar.save_pair(output, original, final, changes, rebuilt)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
