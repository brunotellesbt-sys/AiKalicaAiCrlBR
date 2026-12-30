"""Reservas de Gen 1–4. Endereços de ROM são offsets, os de RAM são absolutos."""
import csv
from hashlib import sha256
import json
import lzma
from pathlib import Path
from runpy import run_path
from struct import unpack_from

from gen1_4_downloads import CURRENT, LAYERS

BOUNDS = {
    "ROM": [(0, 0x2000000)],
    "RAM": [(0x02000000, 0x02040000), (0x03000000, 0x03008000)],
    "trainer": [(1, 65536)], "flag": [(0, 0x1B40)], "var": [(0x4000, 0x4100)],
}
FILE = Path(__file__).with_name("addresses.json")
NATIVE = "gen1-4-joint"


def symbols(root):
    base = root / "mods/hoenn" / NATIVE
    data = lzma.decompress((base / "symbols.xz").read_bytes())
    sections = run_path(str(base / "elf.py"))["headers"](data)[2]
    table, = [s for s in sections if s[1] == 2]
    strings = sections[table[6]][4]
    for pos in range(table[4], table[4] + table[5], table[9]):
        index, address, size = unpack_from("<III", data, pos)
        if not size:
            continue
        start = strings + index
        name = data[start:data.index(b"\0", start)].decode(errors="replace")
        if address >= 0x08000000:
            address = (address - 0x08000000) & ~1
        yield name, address, size


def ranges(groups, rom):
    order = (NATIVE, *LAYERS)
    occupied = {key: [] for key in BOUNDS}
    for layer, info in groups.items():
        if not info["owner"] or layer not in order:
            raise ValueError(f"Origem ou responsável inválido em {layer}")
        for dep in info["requires"]:
            if dep not in groups or order.index(dep) >= order.index(layer):
                raise ValueError(f"Dependência inválida de {layer} em {dep}")
        for row in info["ranges"]:
            name, space = row["name"], row["space"]
            a = int(row["start"], 0)
            b = a + row["size"]
            if not any(lo <= a < b <= hi for lo, hi in BOUNDS[space]):
                raise ValueError(f"Fora do limite em {name}")
            for lo, hi, other in occupied[space]:
                if a < hi and lo < b:
                    raise ValueError(f"Sobreposição entre {name} e {other}")
            occupied[space].append((a, b, name))
            if "sha256" in row and sha256(rom[a:b]).hexdigest() != row["sha256"]:
                raise ValueError(f"Assinatura incorreta de {name}")


def events(rows):
    trainers, positions = set(), set()
    for row in rows:
        trainer = int(row["id"])
        pos = row["map"], int(row["x"]), int(row["y"])
        if trainer in trainers or pos in positions:
            raise ValueError(f"Treinador ou posição duplicada em {row}")
        trainers.add(trainer)
        positions.add(pos)


def validate(root, ed):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    rom = (root / "roms" / name).read_bytes()
    digest = sha256(rom).hexdigest()
    sums = (root / "roms/SHA256SUMS").read_text().splitlines()
    if (digest != json.loads((root / CURRENT).read_bytes())[ed]["rom_sha256"]
            or f"{digest}  {name}" not in sums):
        raise ValueError(f"ROM divergente em {ed}")
    groups = json.loads(FILE.read_text())
    ranges(groups, rom)
    native = set(symbols(root))
    for row in groups[NATIVE]["ranges"]:
        if row["space"] in ("ROM", "RAM") and (row["name"], int(row["start"], 0), row["size"]) not in native:
            raise ValueError(f"Símbolo divergente em {row['name']}")
    # Validar a cadeia depois de #374, inclusive camadas acrescentadas após este teste.
    for layer in reversed(LAYERS[LAYERS.index("gen1-4-curvas-surf"):]):
        base = root / "mods/hoenn" / layer
        meta = json.loads((base / "manifest.json").read_bytes())[ed]
        if digest != meta["rom_sha256"]:
            raise ValueError(f"Base incorreta em {layer} {ed}")
        if layer == "gen1-4-curvas-surf":
            break
        digest = meta["parent_sha256"]
        if layer in groups and "events" in groups[layer]:
            with (base / groups[layer]["events"]).open() as f:
                events(csv.DictReader(f, delimiter="\t"))
