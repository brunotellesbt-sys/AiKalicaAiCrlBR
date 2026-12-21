"""Bancos mistos da campanha. O editor aceita apenas uma divisão por projeto."""

import lzma
from collections import defaultdict
from functools import cache
from runpy import run_path
from struct import iter_unpack, pack, unpack_from

from mapa import ROOT, pointer, read, terrain, unpack_tiles
from projeto import write


@cache
def symbols():
    # O ELF sem dados da campanha serve apenas para identificar tamanhos e nomes.
    base = ROOT / "mods/hoenn/gen1-4-joint"
    data = lzma.decompress((base / "symbols.xz").read_bytes())
    sections = run_path(str(base / "elf.py"))["headers"](data)[2]
    table, = [s for s in sections if s[1] == 2]
    strings = sections[table[6]][4]
    result = {}
    for pos in range(table[4], table[4] + table[5], table[9]):
        index, address, size = unpack_from("<III", data, pos)
        if not 0x08000000 <= address < 0x0A000000:
            continue
        start = strings + index
        name = data[start:data.index(b"\0", start)].decode()
        if name.startswith(("gMetatiles_", "gMetatileAttributes_", "gWildMonHeaders",
                            "sJourneyWildPools", "sJourneyGeneration4Pools", "gHealLocations")):
            result[address - 0x08000000] = name, size
    return result


def indexes(data, layouts):
    counts = defaultdict(int)
    pairs = {}
    for lid, layout in layouts.items():
        _, _, grid, border, fr, _ = terrain(data, layout)
        cut = 640 if fr else 512
        primary = pointer(data, layout + 16)
        secondary = pointer(data, layout + 20)
        pairs[lid] = (fr, primary, secondary)
        for word, in iter_unpack("<H", grid + border):
            tile = word & 1023
            bank, local = (primary, tile) if tile < cut else (secondary, tile - cut)
            counts[bank] = max(counts[bank], local + 1)
    return pairs, counts


def bank(data, addr, capacity, fr, count):
    graphics, colors, blocks, attrs = (pointer(data, addr + i) for i in (4, 8, 12, 16))
    stride = 4 if fr else 2
    # Em bancos reposicionados, usar somente o intervalo comprovado pelo jogo.
    name, length = symbols().get(blocks, ("", 0))
    attr_name, attr_length = symbols().get(attrs, ("", 0))
    if (name.startswith("gMetatiles_") and attr_name.startswith("gMetatileAttributes_")
            and length // 16 == attr_length // stride):
        count = max(count, length // 16)
    # A oficina de Fallarbor exporta o telhado antes de desenhá-lo no mapa.
    if blocks == 0x11C4374 and attrs == 0x11C6574:
        count = max(count, 0x1A0)
    # Bancos locais de Circuit e ilhotas. Incluir os novos blocos na oficina
    # antes de pintar as grades que os referenciam.
    if (blocks, attrs) == (0x12AD418, 0x12AF398):
        count = max(count, 504)
    if (blocks, attrs) == (0x1331D18, 0x1332318):
        count = max(count, 96)
    if count > capacity:
        raise ValueError(f"Banco 0x{addr:x} excede a capacidade")
    art = (unpack_tiles(data, graphics) if data[addr] & 1
           else read(data, graphics, capacity * 32))
    if len(art) > capacity * 32:
        raise ValueError(f"Gráficos inválidos em 0x{addr:x}")
    attributes = read(data, attrs, count * stride)
    if not fr:
        # Campos de colisão e altura ficam na grade. Converter só os atributos.
        attributes = b"".join(pack("<I", (k & 255) | ((k >> 12) << 29))
                              for k, in iter_unpack("<H", attributes))
    return (art.ljust(capacity * 32, b"\0"), read(data, blocks, count * 16),
            attributes, colors)


def export_banks(data, layouts):
    pairs, counts = indexes(data, layouts)
    banks = {}
    ids = {}
    resources = {}
    limits = {}
    for lid, (fr, p, s) in pairs.items():
        cut, palettes = (640, 7) if fr else (512, 6)
        for addr, capacity in ((p, cut), (s, 1024 - cut)):
            if addr not in banks:
                banks[addr] = bank(data, addr, capacity, fr, counts[addr])
        first, second = banks[p], banks[s]
        limits[lid] = (cut, len(first[1]) // 16, len(second[1]) // 16)
        packed = [a.ljust(cut * size, b"\0") + b for a, b, size in
                  zip(first[:3], second[:3], (32, 16, 4), strict=True)]
        colors = [read(data, (first if i < palettes else second)[3] + 32 * i, 32)
                  for i in range(13)]
        # IDs 512..639 e paleta 6 de FireRed vão para o início do secundário.
        # Nenhuma palavra de mapa ou referência de tile muda.
        for secondary, label in enumerate((f"P{p:07X}", f"S{p:07X}X{s:07X}")):
            part = tuple(a[512 * size:] if secondary else a[:512 * size]
                         for a, size in zip(packed, (32, 16, 4), strict=True))
            pals = [colors[i] if (6 <= i < 13 if secondary else i < 6) else bytes(32)
                    for i in range(16)]
            resources[label] = (*part, pals)
            ids[lid, secondary] = "gTileset_" + label
    return ids, resources, limits


def write_banks(root, resources):
    from mapa import save_art

    headers = []
    for label, (art, tiles, attrs, colors) in sorted(resources.items()):
        secondary = label.startswith("S")
        folder = "secondary" if secondary else "primary"
        path = root / "data/tilesets" / folder / label.lower()
        write(path, "metatiles.bin", tiles or bytes(16))
        write(path, "metatile_attributes.bin", attrs or bytes(4))
        save_art(path, art, 512, colors, 6 if secondary else 0)
        headers.append(f"const struct Tileset gTileset_{label} = {{\n"
                       f"    .isCompressed = TRUE,\n"
                       f"    .isSecondary = {str(secondary).upper()},\n}};\n")
    write(root, "src/data/tilesets/headers.h", "".join(headers))
