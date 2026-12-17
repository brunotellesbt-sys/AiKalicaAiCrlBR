"""Primeiro quadro do gráfico de campo. IDs variáveis continuam a cargo da campanha."""

from struct import iter_unpack, unpack_from

from PIL import Image

from mapa import pointer, read, unpack_tiles
from projeto import write


def frames(campaign):
    d = campaign.data
    palettes = {unpack_from("<H", d, p + 4)[0]: p for p in range(0x563030, 0x563838, 8)}
    for token, gid in campaign.defs["event_objects"].items():
        if gid < 567:
            info = pointer(d, 0x56E644 + gid * 4)
            tag = unpack_from("<H", d, info + 2)[0]
            colors = pointer(d, palettes[tag])
        elif 0x4000 <= gid < 0x4000 + 1574:
            species = 0xAAF110 + 260 * (gid - 0x4000)
            info, colors = species + 172, pointer(d, species + 244)
        else:
            continue
        w, h, flags = unpack_from("<hhB", d, info + 8)
        source = pointer(d, pointer(d, info + 28))
        if not (0 < w <= 128 and 0 < h <= 128 and w % 8 == h % 8 == 0):
            raise ValueError(f"Dimensões inesperadas em {token}")
        size = w * h // 2
        data = unpack_tiles(d, source)[:size] if flags & 128 else read(d, source, size)
        if len(data) != size:
            raise ValueError(f"Quadro truncado em {token}")
        yield token, (w, h, data, read(d, colors, 32))


def write_frames(root, sprites):
    refs, info, tables, images = [], [], [], []
    for token, (w, h, data, palette) in sorted(sprites.items()):
        name = "J" + token.split("_")[-1]
        target = f"graphics/object_events/{name}"
        pixels = bytearray(w * h)
        for i, value in enumerate(data):
            tile, inside = divmod(i, 32)
            y, x = divmod(tile, w // 8)
            pos = (8 * y + inside // 4) * w + 8 * x + 2 * (inside % 4)
            pixels[pos] = value & 15
            pixels[pos + 1] = value >> 4
        image = Image.frombytes("P", (w, h), bytes(pixels))
        image.putpalette(bytes(((word >> k) & 31) * 255 // 31
                               for word, in iter_unpack("<H", palette) for k in (0, 5, 10)))
        path = root / (target + ".png")
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, bits=4, transparency=0)
        refs.append(f"    [{token}] = &gInfo_{name},\n")
        info.append(f"const struct ObjectEventGraphicsInfo gInfo_{name} = {{\n"
                    f"    .width = {w},\n    .height = {h},\n    .inanimate = TRUE,\n"
                    f"    .images = sPic_{name},\n}};\n")
        tables.append(f"const struct SpriteFrameImage sPic_{name}[] = {{\n"
                      f"    obj_frame_tiles(gPic_{name}),\n}};\n")
        images.append(f'const u32 gPic_{name}[] = INCBIN_U32("{target}.4bpp");\n')
    folder = root / "src/data/object_events"
    write(folder, "object_event_graphics_info_pointers.h",
          "const struct ObjectEventGraphicsInfo *const gObjectEventGraphicsInfoPointers[] = {\n"
          + "".join(refs) + "};\n")
    write(folder, "object_event_graphics_info.h", "".join(info))
    write(folder, "object_event_pic_tables.h", "".join(tables))
    write(folder, "object_event_graphics.h", "".join(images))
