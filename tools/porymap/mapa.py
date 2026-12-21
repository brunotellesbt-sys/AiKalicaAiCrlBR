"""Preparar só o terreno solicitado e listar o que o Porymap salvou."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack, unpack_from

from projeto import GRID, HERE, demo, project, write

ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "Aqui/alerta-visual-234/ia1"))
from grupos import map_headers, pointer


def read(data, pos, size):
    if pos < 0 or pos + size > len(data):
        raise ValueError("Leitura fora da ROM")
    return data[pos : pos + size]


def unpack_tiles(data, offset):
    if read(data, offset, 1)[0] & 15 in (1, 5, 6):
        from smol import decode

        return decode(data, offset)
    # GBA LZ77, com referências que podem se sobrepor.
    header = int.from_bytes(read(data, offset, 4), "little")
    size = header >> 8
    if header & 255 != 16 or not 0 < size <= 32768 or size % 32:
        raise ValueError("Cabeçalho de tiles inválido")
    p = offset + 4
    result = bytearray()
    while len(result) < size:
        mask = read(data, p, 1)[0]
        p += 1
        for bit in range(7, -1, -1):
            if mask & (1 << bit):
                token = int.from_bytes(read(data, p, 2), "big")
                p += 2
                distance = (token & 4095) + 1
                if distance > len(result):
                    raise ValueError("Distância LZ77 inválida")
                for _ in range((token >> 12) + 3):
                    result.append(result[-distance])
            else:
                result.extend(read(data, p, 1))
                p += 1
            if len(result) >= size:
                break
    return bytes(result[:size])


def save_bank(folder, data, offset, count, capacity, stride, active_pals):
    # Não ler metatiles depois do maior ID utilizado pela grade e pela borda.
    def source(field, size):
        return read(data, pointer(data, offset + field), size)

    write(folder, "metatiles.bin", source(12, count * 16) if count else bytes(16))
    write(
        folder,
        "metatile_attributes.bin",
        source(16, count * stride) if count else bytes(stride),
    )
    if data[offset] & 1:
        tiles = unpack_tiles(data, pointer(data, offset + 4))
    else:
        tiles = source(4, capacity * 32)
    palettes = [
        read(data, pointer(data, offset + 8) + i * 32, 32)
        if i in active_pals else bytes(32) for i in range(16)
    ]
    save_art(folder, tiles, capacity, palettes, active_pals.start)


def save_art(folder, tiles, capacity, palettes, first):
    from PIL import Image

    if len(tiles) > capacity * 32:
        raise ValueError("Tiles excedem o banco")
    # 4 bpp em blocos de 8×8, 16 blocos por linha do PNG indexado do editor.
    pixels = bytearray(capacity * 64)
    for i, byte in enumerate(tiles):
        tile, inside = divmod(i, 32)
        pos = (
            (tile // 16) * 1024
            + (tile % 16) * 8
            + (inside // 4) * 128
            + 2 * (inside % 4)
        )
        pixels[pos] = byte & 15
        pixels[pos + 1] = byte >> 4
    image = Image.frombytes("P", (128, capacity // 2), bytes(pixels))
    for i, palette in enumerate(palettes):
        colors = [
            tuple(((word >> k) & 31) * 255 // 31 for k in (0, 5, 10))
            for (word,) in iter_unpack("<H", palette)
        ]
        if i == first:
            image.putpalette(bytes(c for color in colors for c in color))
        write(
            folder,
            f"palettes/{i:02d}.pal",
            "JASC-PAL\n0100\n16\n" + "".join(f"{r} {g} {b}\n" for r, g, b in colors),
        )
    image.save(folder / "tiles.png", bits=4)


def terrain(data, layout):
    w, h = unpack_from("<II", data, layout)
    version, bw, bh = read(data, layout + 24, 3)
    if not version:
        bw = bh = 2
    # O formato FRLG e o Porymap guardam um byte por dimensão da borda.
    # A área é o produto de dois valores de 1 a 255.
    if version not in (0, 1) or not 0 < w * h <= 65536 or not bw or not bh:
        raise ValueError("Layout incompatível")
    grid = read(data, pointer(data, layout + 12), 2 * w * h)
    border = read(data, pointer(data, layout + 8), 2 * bw * bh)
    return w, h, grid, border, version, (bw, bh)


def prepare(root, data, layout):
    info = terrain(data, layout)
    _, _, grid, border, frlg, _ = info
    cut, stride, pals = (640, 4, 7) if frlg else (512, 2, 6)
    ids = {v & 1023 for (v,) in iter_unpack("<H", grid + border)}
    counts = [
        max((i + 1 for i in ids if i < cut), default=0),
        max((i - cut + 1 for i in ids if i >= cut), default=0),
    ]
    project(root, *info)
    banks = root / "data/tilesets"
    save_bank(
        banks / "primary/base",
        data,
        pointer(data, layout + 16),
        counts[0],
        cut,
        stride,
        range(pals),
    )
    save_bank(
        banks / "secondary/local",
        data,
        pointer(data, layout + 20),
        counts[1],
        1024 - cut,
        stride,
        range(pals, 13),
    )
    return counts


def pair(key):
    g, n = map(int, key.split("."))
    maps = []
    hashes = {}
    for ed in ("Normal", "Hard"):
        path = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
        data = path.read_bytes()
        hashes[ed] = sha256(data).hexdigest()
        if (
            f"{hashes[ed]}  {path.name}"
            not in (path.parent / "SHA256SUMS").read_text().splitlines()
        ):
            raise ValueError(f"Confira {path.name} e SHA256SUMS")
        layouts = {(a, b): pointer(data, h) for a, b, h in map_headers(data)}
        layout = layouts[g, n]
        grid = pointer(data, layout + 12)
        shared = [k for k, addr in layouts.items() if pointer(data, addr + 12) == grid]
        if len(shared) > 1:
            raise ValueError(
                f"Grade compartilhada por {shared}. Isole o layout antes da edição."
            )
        maps.append((data, layout))
    if terrain(*maps[0]) != terrain(*maps[1]):
        raise ValueError("As grades da Normal e da Hard divergem")
    return maps[0], hashes


def edits(original, saved, width, cut, counts):
    if len(original) != len(saved):
        raise ValueError(
            "Grade redimensionada. Conferir conexões e eventos na montagem."
        )
    for i, ((old,), (new,)) in enumerate(
        zip(iter_unpack("<H", original), iter_unpack("<H", saved), strict=True)
    ):
        if old == new:
            continue
        tile = new & 1023
        if not (tile < counts[0] or cut <= tile < cut + counts[1]):
            raise ValueError(
                f"Metatile fora dos bancos preparados em {i % width},{i // width}"
            )
        yield {"x": i % width, "y": i // width, "antes": old, "depois": new}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("demo").add_argument("folder", type=Path)
    cmd = commands.add_parser("preparar")
    cmd.add_argument("mapa", help="grupo.número do trecho em edição")
    cmd.add_argument("folder", type=Path)
    commands.add_parser("alteracoes").add_argument("folder", type=Path)
    args = parser.parse_args()
    root = args.folder
    if args.action == "demo":
        demo(root)
    elif args.action == "preparar":
        src, hashes = pair(args.mapa)
        counts = prepare(root, *src)
        write(
            root, "origem.json", {"mapa": args.mapa, "roms": hashes, "bancos": counts}
        )
    else:
        meta = json.loads((root / "origem.json").read_bytes())
        src, hashes = pair(meta["mapa"])
        if meta["roms"] != hashes:
            raise ValueError("A base avançou. Concilie a grade com a nova versão.")
        w, h, grid, border, frlg, _ = terrain(*src)
        layout = json.loads((root / "data/layouts/layouts.json").read_bytes())[
            "layouts"
        ][0]
        if (layout["width"], layout["height"]) != (w, h) or (
            root / GRID.with_name("border.bin")
        ).read_bytes() != border:
            raise ValueError("Borda ou dimensões alteradas. Revisar separadamente.")
        delta = list(
            edits(
                grid,
                (root / GRID).read_bytes(),
                w,
                640 if frlg else 512,
                meta["bancos"],
            )
        )
        print(json.dumps({**meta, "alteracoes": delta}, indent=2))


if __name__ == "__main__":
    main()
