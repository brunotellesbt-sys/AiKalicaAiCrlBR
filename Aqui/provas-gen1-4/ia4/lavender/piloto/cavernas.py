"""Attach the cave exits to an existing, reciprocal south-facing landing."""

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MODS = ROOT / "mods/hoenn"
sys.path.insert(0, str(HERE.parents[1] / "camaras"))
from testar import patch

HALL = (83, 5)
ISLAND = (92, 36)
GARDEN = (98, 44)
CERULEAN = (35, 72)
LUNAR = ((97, 15), (97, 16))
NEW_MARKERS = {488: (99, 32), 491: (99, 32), 492: (182, 72)}


def assemble(source):
    with tempfile.TemporaryDirectory() as folder:
        obj = Path(folder) / "resume.o"
        out = obj.with_suffix(".bin")
        subprocess.run(
            ["arm-none-eabi-as", "-o", obj, "-"], input=source.encode(), check=True
        )
        subprocess.run(
            ["arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", obj, out],
            check=True,
        )
        return out.read_bytes()


def known_resume(rom):
    if rom[0x151292:0x151296] == bytes.fromhex("98f375fe"):
        return True
    # After the island repair the call goes through a short wrapper.
    # Check the complete wrapper, including its destination and island list.
    path = str(MODS / "gen1-4-fachadas")
    if path not in sys.path:
        sys.path.insert(0, path)
    from fachadas import HOOK, STUB, call, caves, loader

    if rom[HOOK : HOOK + 4] != call(STUB):
        return False
    block = rom[STUB : STUB + 128]
    if block == loader(caves()).ljust(128, b"\0"):
        return True
    # The hall patch extends only the list of static rooms.
    path = str(MODS / "gen1-4-vestibulos")
    if path not in sys.path:
        sys.path.insert(0, path)
    from vestibulos import resume

    return block == resume()


def migrate(rom):
    # Rebuild the exact #195 routine before extending it. Preserve the tower,
    # the other static rooms and the weather reset for the garden.
    original = (MODS / "gen1-4-fiery-victory/interiores-continue.s").read_text()
    tower = (MODS / "gen1-4-lavender-workshop/tower.s").read_text()
    marker = "    cmp r1, #83"
    branch = "    b original"
    assert original.count(marker) == tower.count(branch) == 1
    after = tower.replace(branch, (HERE / "escada.s").read_text() + branch)
    start, end = 0x4E9F80, 0x4EA000
    old, new = [
        assemble(original.replace(marker, block + marker)) for block in (tower, after)
    ]
    if (
        not known_resume(rom)
        or rom[start:end] != old.ljust(end - start, b"\0")
        or len(new) > end - start
    ):
        raise ValueError("Continue routine changed or allocation exceeded")
    rom[start:end] = new.ljust(end - start, b"\0")


def relocate(rom, beach, door, landing):
    def warp(room, number=0):
        return patch.entrance(rom, *room, number)

    def target(room, number=0):
        return bytes((number, room[1], room[0]))

    def redirect(room, old, new):
        offset = warp(room) + 5
        if rom[offset : offset + 3] != old:
            raise ValueError(("unexpected old door", room))
        rom[offset : offset + 3] = new

    if struct.unpack_from("<HHBBBB", rom, warp(beach, door)) != (*landing, 3, 0, 5, 83):
        raise ValueError("Missing beach entrance to 83.5")
    redirect(HALL, target(ISLAND), target(beach, door))
    redirect(ISLAND, target(HALL), target(GARDEN))
    redirect(GARDEN, target(CERULEAN, 8), target(ISLAND))
    # Remove only the ninth (last) warp. Preserve all original ladders and events.
    floor = patch.header(rom, *CERULEAN)
    events = patch.ptr(rom, floor + 4)
    layout = patch.ptr(rom, floor)
    tile = patch.ptr(rom, layout + 12) + 2 * (40 * 6 + 5)
    if (
        rom[events + 1] != 9
        or struct.unpack_from("<II", rom, layout) != (40, 23)
        or struct.unpack_from("<HHBBBB", rom, warp(CERULEAN, 8)) != (5, 6, 3, 0, 44, 98)
        or struct.unpack_from("<H", rom, tile) != (0x3285,)
    ):
        raise ValueError("Unexpected Cerulean layout")
    rom[events + 1] = 8
    struct.pack_into("<H", rom, tile, 0x3281)
    migrate(rom)

    # Reuse the native names, including the original name on Cerulean 2F.
    def point(room):
        key = room[0] * 256 + room[1]
        [offset] = [
            p
            for p in range(0x9E6FE8, 0x9EA918, patch.POINT.size)
            if struct.unpack_from("<H", rom, p)[0] == key
        ]
        return offset, patch.POINT.unpack_from(rom, offset)

    gratitude = point(CERULEAN)[1][-1]
    cerulean = point((35, 73))[1][-1]
    assert (gratitude, cerulean) == (0x08412298, 0x0841206B)
    for room in (CERULEAN, GARDEN, HALL, *LUNAR):
        offset, (key, section, x, y, name) = point(room)
        h = patch.header(rom, *room)
        assert rom[h + 20] == section
        if room in (HALL, *LUNAR):
            assert (section, x, y) == (147, 182, 72)
            section = rom[patch.header(rom, *beach) + 20]
            x, y = NEW_MARKERS[488]
        else:
            assert (section, x, y) == (141, 68, 14)
            if room == GARDEN:
                section, x, y, name = 147, *NEW_MARKERS[492], gratitude
                rom[h + 26] |= 8
            else:
                name = cerulean
        rom[h + 20] = section
        patch.POINT.pack_into(rom, offset, key, section, x, y, name)
    # Touch just three fixed markers. In particular keep Birth Island and #202.
    for dex, room in zip((488, 491, 492), (*LUNAR, GARDEN), strict=True):
        [offset] = [
            p
            for p in range(0x90495C, 0x9098B4, patch.AREA.size)
            if struct.unpack_from("<H", rom, p)[0] == dex
        ]
        old = (68, 14) if dex == 492 else (182, 72)
        assert patch.AREA.unpack_from(rom, offset) == (
            dex,
            room[0] * 256 + room[1],
            *old,
            1,
            0,
        )
        rom[offset + 4 : offset + 6] = bytes(NEW_MARKERS[dex])
    return rom
