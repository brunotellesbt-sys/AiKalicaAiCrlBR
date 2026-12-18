"""Round-trip dos dois fundos 4bpp do Atlas próprio da Journey."""

from io import BytesIO
import struct

TILES = 0x915CB8
INDEX = 0x9EA918
ZOOM = (0x9098B4, 0x9DABE8)
PAL = (0x9048B4, 0x9187F8)


def raw(rom, addresses, size):
    copies = [rom[a : a + size] for a in addresses]
    if any(c != copies[0] for c in copies):
        raise ValueError("Os dois consumidores do Atlas divergem")
    return copies[0]


def palette(rom):
    return [
        ((color >> shift) & 31) * 255 // 31
        for color in struct.unpack("<16H", raw(rom, PAL, 32))
        for shift in (0, 5, 10)
    ]


def read(rom, scale):
    if scale == 2:
        packed = raw(rom, ZOOM, 224 * 224)
    else:
        tiles = struct.unpack_from("<1024H", rom, INDEX)
        packed = bytearray()
        for y in range(112):
            for x in range(28):
                code = tiles[(y // 8 + 3) * 32 + 1 + x]
                if code >= 292:
                    raise ValueError("Índice de bloco inesperado")
                pos = TILES + 32 * code + 4 * (y % 8)
                packed.extend(rom[pos : pos + 4])
    return bytearray(n for b in packed for n in (b & 15, b >> 4))


def image(rom, pixels, width):
    from PIL import Image

    f = Image.frombytes("P", (width, len(pixels) // width), bytes(pixels))
    f.putpalette(palette(rom))
    return f


def chart(rom):
    from PIL import Image

    data = BytesIO()
    image(rom, read(rom, 1), 224).convert("RGB").resize((1120, 560), Image.Resampling.NEAREST).save(
        data, "PNG"
    )
    return data.getvalue()


def blocks(pixels, width):
    ids, numbers = {}, []
    for y in range(0, len(pixels) // width, 8):
        for x in range(0, width, 8):
            tile = b"".join(pixels[j * width + x : j * width + x + 8] for j in range(y, y + 8))
            numbers.append(ids.setdefault(tile, len(ids)))
    return list(ids), numbers


def packed(data):
    return bytes(a | (b << 4) for a, b in zip(data[::2], data[1::2], strict=True))


def encode(rom, pixels, scale):
    if scale == 2:
        stream = packed(pixels)
        for start in ZOOM:
            rom[start : start + len(stream)] = stream
    else:
        # Guardar o bloco 0 transparente e respeitar o limite original de VRAM.
        tiles, ids = blocks(pixels, 224)
        if len(tiles) > 291:
            raise ValueError("O fundo excede o banco do menu")
        for i, tile in enumerate(tiles, 1):
            start = TILES + i * 32
            rom[start : start + 32] = packed(tile)
        for i, code in enumerate(ids):
            index = (i // 28 + 3) * 32 + 1 + i % 28
            struct.pack_into("<H", rom, INDEX + 2 * index, code + 1)
    if read(rom, scale) != pixels:
        raise ValueError("O Atlas gravado difere da grade do editor")


def export_atlas(root, roms, write):
    maps = []
    for scale in (1, 2):
        w = 224 * scale
        normal, hard = roms["Normal"], roms["Hard"]
        pixels = read(normal, scale)
        if pixels != read(hard, scale) or palette(normal) != palette(hard):
            raise ValueError("As edições devem compartilhar o Atlas")
        tiles, ids = blocks(pixels, w)
        if len(tiles) > 1024:
            raise ValueError("Mais de 1024 blocos no editor")
        prefix = f"graphics/journey/atlas{scale}"
        bank = bytearray(128 * 8 * ((len(tiles) + 15) // 16))
        for i, tile in enumerate(tiles):
            for j in range(8):
                start = (i // 16 * 8 + j) * 128 + i % 16 * 8
                bank[start : start + 8] = tile[j * 8 : j * 8 + 8]
        data = BytesIO()
        image(normal, bank, 128).save(data, "PNG")
        write(root, prefix + ".png", data.getvalue())
        write(root, prefix + ".bin", struct.pack(f"<{len(ids)}H", *ids))
        maps.append(
            dict(
                alias=f"Journey {scale}x",
                layout=None,
                tilemap=dict(
                    width=w // 8,
                    height=14 * scale,
                    format="4bpp",
                    tileset_path=prefix + ".png",
                    tilemap_path=prefix + ".bin",
                ),
            )
        )
    write(root, "src/data/region_map/porymap_config.json", dict(region_maps=maps))


def atlas_files(scale):
    return {f"graphics/journey/atlas{scale}.{ext}" for ext in ("png", "bin")}


def edited_pixels(folder, scale, colors):
    """Interpretar o fundo como no Region Map Editor, inclusive inversões H/V."""
    from PIL import Image

    prefix = folder / f"graphics/journey/atlas{scale}"
    with Image.open(prefix.with_suffix(".png")) as src:
        if (
            src.mode != "P"
            or src.width != 128
            or src.height % 8
            or src.height > 512
            or src.getpalette() != colors
            or src.getextrema()[1] > 15
            or "transparency" in src.info
        ):
            raise ValueError(f"Banco ou paleta de 4 bpp inválidos em {prefix.name}")
        bank = src.tobytes()

    width = 224 * scale
    data = prefix.with_suffix(".bin").read_bytes()
    if len(data) != 28 * 14 * scale**2 * 2:
        raise ValueError("Dimensões do fundo divergentes")
    pixels = bytearray(width * 112 * scale)
    for i, (code,) in enumerate(struct.iter_unpack("<H", data)):
        idx = code & 1023
        if code >> 12 or idx >= len(bank) // 64:
            raise ValueError("Bloco ou paleta inexistente no Atlas")
        u = (idx // 16) * 1024 + idx % 16 * 8
        y, x = divmod(i, width // 8)
        for j in range(8):
            pos = u + (7 - j if code & 2048 else j) * 128
            row = bank[pos : pos + 8]
            start = (8 * y + j) * width + 8 * x
            pixels[start : start + 8] = row[::-1] if code & 1024 else row
    return pixels


def patch_atlas(rom, folder, changes):
    done = set()
    for scale in (1, 2):
        changed = changes & atlas_files(scale)
        if changed:
            pixels = edited_pixels(folder, scale, palette(rom))
            if read(rom, scale) == pixels:
                raise ValueError("Edição do Atlas sem efeito visível")
            encode(rom, pixels, scale)
            done.update(changed)
    return done


def verify_atlas(workspace, rebuilt, roms, changes):
    # A compactação pode renumerar blocos. Comparar a tela inteira já
    # expandida com as duas ROMs e com a nova exportação antes de aceitar.
    checked = set()
    for scale in (1, 2):
        names = atlas_files(scale)
        if changes & names:
            for rom in roms.values():
                for folder in (workspace, rebuilt):
                    if edited_pixels(folder, scale, palette(rom)) != read(rom, scale):
                        raise ValueError("Os pixels do Atlas não conferem")
            checked.update(names)
    return checked
