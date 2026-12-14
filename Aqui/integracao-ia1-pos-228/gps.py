"""Testa o posicionamento físico e lê os dois zooms do Atlas aberto pelo controle."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from atlas_lunar import BASE, BEACH, CHUNK, HERE, HEIGHT, MOON, ORIGIN, ROOT, SCRATCH, WIDTH, patch
from migracao import LUA, at, play
from cavernas import assemble
from margem import EAST, ZOOM
from validate_atlas_approved_routes import capture_atlas
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-dewford-ivs"))
from test_services import Services

MENU = dict(
    gMain=0x030067D4, sJourneyWorldMap=0x02009A78, sStartMenuCursorPos=0x0203AE9C,
    sCurrentStartMenuActions=0x0203AEA0, sNumStartMenuActions=0x0203AEAE,
    CB2_JourneyWorldMap=0x0817AAC4, StartMenuWorldMapCallback=0x0821E0E8, sStartMenuItems=0x09091950,
)
POINTS = {"curva": (34, 42), "noroeste": (29, 11), "nordeste": (39, 11), "praia": (34, 20)}


def zoom_pixel(c, x, y):
    # BG1 is the actual loaded Atlas, below the field cursor on BG0.
    control = c.read16(0x0400000A)
    blocks = 0x06000000 + (control >> 8 & 31) * 2048
    tiles = 0x06000000 + (control >> 2 & 3) * 16384
    assert 0 <= x < 224 and 0 <= y < 112
    tile = c.read16(blocks + 2 * ((y // 8 + 3) * 32 + x // 8 + 1))
    assert tile < 1024, (hex(control), x, y, tile)
    pixel = c.read8(tiles + 32 * tile + 4 * (y % 8) + x % 8 // 2)
    return (pixel >> (4 * (x % 2))) & 15


def menu(game, pos, sand):
    c = game.c
    gps = tuple((a + b) // 8 for a, b in zip(ORIGIN, pos))
    assert Services(game).native(0x0817AF6C) == gps[0] + 256 * gps[1]
    views = {}

    def read(tag):
        ptr = c.read32(MENU["sJourneyWorldMap"])
        x, y, zoom, left, top = (c.read8(ptr + i) for i in range(2060, 2065))
        assert (x, y) == gps and tag == f"atlas-{zoom + 1}x"
        scale = 1 + zoom
        assert (left, top) == ((x - 56, y - 28) if zoom else (0, 0))

        def pixel(u, v):
            return zoom_pixel(c, u - scale * left, v - scale * top)

        east = [pixel(*point) for point in (ZOOM if zoom else EAST)]
        assert east == [3, 3], (tag, pos, east)
        for u, v in sand:
            assert pixel(u // (8 // scale), v // (8 // scale)) != 1
        views[tag] = dict(gps=gps, origin=[left, top], east=east, sand=len(sand))

    capture_atlas(dict(lib=c, s=MENU, press=game.press, step=lambda f: c.frames(f, 0), picture=read))
    game.press(2, wait=200)
    game.press(2, wait=90)
    at(game, BEACH, pos, pos[1] >= 23)
    return views


def positions(game):
    c = game.c
    obj = 0x02001590 + 36 * c.read8(0x02001565) + 16
    initial = c.read32(obj)
    addr, output = 0x0203B040, 0x0203B0A0
    code = assemble((HERE / "linha.s").read_text())
    assert addr + len(code) <= output and output + WIDTH * 2 <= 0x0203AEC0 + 1000
    for i, byte in enumerate(code):
        c.write8(addr + i, byte)
    svc = Services(game)
    proof = bytearray()
    for y in range(HEIGHT):
        assert svc.native(addr, obj, y + 7, output) == WIDTH
        assert c.read32(obj) == initial
        for x in range(WIDTH):
            actual = c.read16(output + 2 * x)
            expected = (ORIGIN[0] + x) // 8 + 256 * ((ORIGIN[1] + y) // 8)
            assert actual == expected, (x, y, actual, expected)
            proof.extend(struct.pack("<H", actual))
    return dict(points=len(proof) // 2, sha256=sha256(proof).hexdigest())


def indices(game, data):
    svc = Services(game)
    size = 533 * CHUNK.size
    chunks = list(CHUNK.iter_unpack(data[SCRATCH:SCRATCH + size]))
    assert chunks[-1] == (MOON, *ORIGIN, WIDTH, HEIGHT)
    for i, (m, x, y, w, h) in enumerate(chunks):
        address = BASE + SCRATCH + CHUNK.size * i
        room = divmod(m, 256)
        header = BASE + patch.header(data, *room)
        assert svc.native(0x08150010, *room) == address, room
        assert svc.native(0x0815014C, header) == address, room
        for xy in ((x, y), (x + w - 1, y + h - 1)):
            assert svc.native(0x08150064, *xy) == address, (room, xy)
    assert svc.native(0x08171074, MOON) == 0x4C12
    assert svc.native(0x08150010, 96, 7) == 0
    assert svc.native(0x08150064, 761, 240) == 0
    return dict(chunks=len(chunks), corners=2 * len(chunks), habitat=[76, 18])


def test(args):
    data = args.rom.read_bytes()
    layout = patch.ptr(data, patch.header(data, *BEACH))
    start = patch.ptr(data, layout + 12)
    grid = struct.unpack_from(f"<{WIDTH * HEIGHT}H", data, start)
    sand = [(ORIGIN[0] + i % WIDTH, ORIGIN[1] + i // WIDTH) for i, w in enumerate(grid)
            if w >> 12 == 3 and w != 0x30A9]
    assert len(sand) == 161
    result = dict(rom=sha256(data).hexdigest(), menus={})
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with TemporaryDirectory() as td, ZipFile(LUA / "provas.zip") as z:
        tmp = Path(td)
        for key, pos in POINTS.items():
            src = tmp / "start.sav"
            src.write_bytes(z.read(f"{args.ed}/{key}.sav"))
            with play(core, args.rom.resolve(), src, tmp) as game:
                at(game, BEACH, pos, pos[1] >= 23)
                result["menus"][key] = menu(game, pos, sand)
                print(args.ed, key, result["menus"][key], flush=True)
                if key == "curva":
                    result["gps"] = positions(game)
                    print(args.ed, result["gps"], flush=True)
                    result["registry"] = indices(game, data)
                    at(game, BEACH, pos, True)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("rom", "bridge", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("ed", choices=("Normal", "Hard"))
    args = p.parse_args()
    (args.out / f"gps-{args.ed}.json").write_text(json.dumps(test(args), indent=2) + "\n")
