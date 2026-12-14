"""Legacy batteries, public access, both ways upstairs and the whole building."""

import argparse
import ctypes
import struct
import sys
from pathlib import Path

from PIL import Image
from continuidade import A, CITY, DOWN, HERE, LEFT, LOBBY, UP, digest, execute, record, reload

sys.path.insert(0, str(HERE.parents[2] / "tools/hoenn"))
from build_gen1_4_good_rod import map_header, pointer

RIGHT = 16


def terrain(g):
    # Full terrain from ROM blocks and the active GBA tiles and palette.
    # Actors, animation, messages and occlusions are reviewed in the live frames.
    c = g.c
    data = g.rom.read_bytes()
    group, num = g.location()
    layout = pointer(data, map_header(data, 256 * group + num))
    w, h = struct.unpack_from("<II", data, layout)
    base = [pointer(data, pointer(data, layout + i) + 12) for i in (16, 20)]
    tiles = bytes(c.read8(0x06000000 + i) for i in range(32768))
    pal = [
        tuple((c.read16(0x05000000 + i * 2) >> j & 31) * 255 // 31 for j in (0, 5, 10))
        for i in range(256)
    ]
    image = Image.new("RGB", (16 * w, 16 * h))
    cache = {}
    for cell, b in enumerate(struct.unpack_from(f"<{w*h}H", data, pointer(data, layout + 12))):
        mid = b & 1023
        if mid not in cache:
            tile = Image.new("RGB", (16, 16))
            entries = struct.unpack_from("<8H", data, base[mid >= 640] + 16 * (mid % 640))
            for i, t in enumerate(entries):
                for y in range(8):
                    for x in range(8):
                        xx, yy = (7 - x if t & 1024 else x), (7 - y if t & 2048 else y)
                        k = tiles[(t & 1023) * 32 + 4 * yy + xx // 2] >> (4 * (xx % 2)) & 15
                        if i < 4 or k:
                            tile.putpixel(
                                (8 * (i % 2) + x, 8 * (i // 2 % 2) + y), pal[16 * (t >> 12) + k]
                            )
            cache[mid] = tile
        image.paste(cache[mid], (16 * (cell % w), 16 * (cell // w)))
    image.save(g.output / f"mapa-{group}-{num}.png")


def landing(g, name, n):
    row = record(g, name)
    assert g.location() == (35, n) and not g.unlocked()
    assert set(g.actors()) == {"255"}
    assert not g.var(0x415C) and row["flags"] == [False, True, False, False]
    # Always finish the message with a button. Do not position the return.
    g.press(A, 2, 410)
    row = record(g, name + "-volta")
    assert g.location() == LOBBY and g.position() == (8, 18) and g.unlocked()
    assert row["flags"] == [False, True, False, False]


def migration(g, candidate):
    old = g.rom
    for label, loc, point in [
        ("rua", CITY, (24, 16)),
        ("saguao", LOBBY, (3, 8)),
        ("cartao", (35, 51), (22, 20)),
    ]:
        # Reset the old cartridge independently, using the original pre-Silph seed.
        if label != "rua":
            g.c.stop()
            g.rom = old
            g.boot(g.folder / "seed.sav")
            g.fast_text()
        g.locate(loc, point)
        record(g, label + "-base")
        save = g.folder / (label + ".sav")
        sha = g.save_continue(save)
        before = g.state()
        g.c.stop()
        g.rom = candidate.resolve()
        g.boot(save)
        g.c.frames(130, 0)
        row = record(g, label + "-migrado")
        row.update(save=sha, candidate=digest(candidate))
        assert g.state() == before and row["flags"] == [False, True, False, False]
        if label == "rua":
            assert "10" in g.actors() and not set(map(str, range(1, 9))) & set(g.actors())
            reload(g, "rua-novo-save")
        elif label == "saguao":
            assert g.actors()["1"] == [3, 7]
            g.press(UP, 1, 30)
            g.press(A, 2, 120)
            assert not g.unlocked()
            record(g, "recepcao")
            g.chat()
        else:
            landing(g, "antigo-5f", 51)


def building(g):
    g.locate(CITY, (33, 32))
    terrain(g)
    record(g, "chegada")
    g.walk(UP)
    g.press(UP, 12, 350)
    assert g.location() == LOBBY and g.position() == (8, 20)
    record(g, "entrada")
    terrain(g)
    g.press(DOWN, 12, 380)
    record(g, "saida")
    assert g.location() == CITY and g.unlocked()
    g.locate(LOBBY, (22, 4))
    g.press(UP, 12, 360)
    terrain(g)
    landing(g, "elevador", 58)
    g.locate(LOBBY, (30, 2))
    g.walk(RIGHT)
    g.press(RIGHT, 12, 360)
    terrain(g)
    landing(g, "escada", 48)
    for n, xy in enumerate(
        [(30, 2), (30, 2), (22, 20), (26, 2), (3, 5), (28, 2), (18, 2), (8, 2), (5, 18)], 49
    ):
        try:
            g.warp((35, n), *xy)
        except AssertionError:
            # warp() expects free controls. Here the message must hold them.
            pass
        g.c.frames(250, 0)
        terrain(g)
        landing(g, f"andar-{n-46}", n)
    reload(g, "saguao-continue")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("bridge", "base", "roms", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    args = parser.parse_args()
    ed = args.edition
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.read32.restype = ctypes.c_uint32
    core.image.restype = ctypes.c_void_p
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old = (args.base / name).resolve()
    rom = args.roms / name
    seed = "A/vinte/insignia-20"
    execute(core, old, args.out / ed / "legado", ed, seed, lambda g: migration(g, rom))
    execute(core, rom, args.out / ed / "predio", ed, seed, building)
