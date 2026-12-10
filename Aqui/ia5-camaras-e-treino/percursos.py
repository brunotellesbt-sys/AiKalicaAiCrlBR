"""Exercise chamber entrances and exits on an authenticated release in headless mGBA."""

import argparse
import ctypes
import hashlib
import json
import struct
import sys
import tempfile
from collections import deque
from pathlib import Path

from auditar import BASE, ROOT, Cartridge, read_symbols, rows

sys.path.insert(0, str(ROOT / "mods/hoenn/porygon-prayer"))
from test_native import BUTTONS, Run

DIRECTIONS = [(0, -1, "up"), (-1, 0, "left"), (1, 0, "right"), (0, 1, "down")]


def path_to(terrain, start, goal, blocked):
    width, height, blocks = terrain
    previous = {start: None}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            path = []
            point = goal
            while point != start:
                point, direction = previous[point]
                path.append(direction)
            return path[::-1]
        for dx, dy, direction in DIRECTIONS:
            point = x + dx, y + dy
            if not (0 <= point[0] < width and 0 <= point[1] < height):
                continue
            tile = blocks[point[1] * width + point[0]]
            if point not in previous and point not in blocked and not tile & 0xC00 and tile >> 12 != 1:
                queue.append(point)
                previous[point] = ((x, y), direction)
    raise ValueError((start, goal))


def occupied(cart, name):
    events = cart.events(name)
    result = set()
    for count, ptr_offset, stride, xy_offset in (
        (0, 4, 24, 4),
        (1, 8, 8, 0),
        (2, 12, 16, 0),
        (3, 16, 12, 0),
    ):
        start = cart.word(BASE + events + ptr_offset) - BASE
        result.update(
            struct.unpack_from("<hh", cart.rom, start + stride * i + xy_offset)
            for i in range(cart.rom[events + count])
        )
    return result


def transfer(run, key, target):
    for frames, buttons in [(4, key)] * 9 + [(12, 0)] * 28:
        run.c.frames(frames, buttons)
        if run.location() == target:
            run.c.frames(165, 0)
            return
    raise AssertionError(("porta", target, run.location(), run.position()))


def place(run, map_id, start):
    try:
        run.warp(map_id, *start)
    except AssertionError:
        # An arrival dialogue can interrupt placement before the avatar appears.
        if run.location() != map_id or run.unlocked():
            raise
        for _ in range(12):
            run.press(2, wait=75)
            if run.unlocked():
                break
        assert run.unlocked() and run.position() == start


def visit(run, cart, row):
    parent, room = row["parent"], row["room"]
    pid, rid = (cart.map_ids[cart.symbols[n]] for n in (parent, room))
    door, exit_tile, actor = (tuple(row[k]) for k in ("entrance", "exit", "position"))
    parent_floor, floor = cart.terrain(parent), cart.terrain(room)
    unavailable = occupied(cart, parent)
    for dx, dy, direction in DIRECTIONS:
        start = door[0] - dx, door[1] - dy
        if start in unavailable:
            continue
        try:
            path_to(parent_floor, door, start, set())
        except ValueError:
            continue
        break
    else:
        raise ValueError(("sem aproximação", parent, door))
    place(run, pid, start)
    transfer(run, BUTTONS[direction], rid)
    landing = run.position()
    obstacles = occupied(cart, room) - {exit_tile}
    for dx, dy, _ in DIRECTIONS:
        near = actor[0] - dx, actor[1] - dy
        try:
            path = path_to(floor, landing, near, obstacles | {exit_tile})
        except ValueError:
            continue
        break
    else:
        raise ValueError(("sem aproximação", room, actor))
    for step in path:
        run.walk(step, 1)
    assert run.position() == near
    visible = 1 in run.visible()
    assert visible == (row["national_dex"] != 489), (room, run.visible())
    back = path_to(floor, near, exit_tile, obstacles)
    for step in back[:-1]:
        run.walk(step, 1)
    direction = back[-1]
    before = run.position()
    for _ in range(8):
        run.c.frames(3, BUTTONS[direction])
        if run.position() != before:
            break
    run.c.frames(150, 0)
    if run.location() == rid:
        # An arrow exit may require another press toward the edge of the room.
        assert run.position() == exit_tile, (room, run.position(), exit_tile)
        layout = cart.word(cart.symbols[room])
        frlg = cart.rom[layout - BASE + 24]
        primary, size = (640, 4) if frlg else (512, 2)
        tile = floor[2][exit_tile[1] * floor[0] + exit_tile[0]] & 1023
        tileset = cart.word(layout + (16 if tile < primary else 20))
        offset = cart.word(tileset + 16) - BASE + size * (tile if tile < primary else tile - primary)
        behavior = int.from_bytes(cart.rom[offset : offset + size], "little") & (511 if frlg else 255)
        key = {0x62: 16, 0x63: 32, 0x64: 64, 0x65: 128}[behavior]
        transfer(run, key, pid)
    run.c.frames(60, 0)
    assert run.location() == pid and max(abs(run.position()[i] - door[i]) for i in range(2)) <= 1
    return dict(
        dex=row["national_dex"],
        partida=start,
        chegada=landing,
        observacao=near,
        ator_visivel=visible,
        retorno=run.position(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("rom", "symbols", "library", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--dex", type=int, nargs="+")
    args = p.parse_args()
    save = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{args.edition.lower()}-24-insignias.sav"
    cart = Cartridge(args.rom, args.edition, read_symbols(args.symbols))
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    cases = []
    with tempfile.TemporaryDirectory() as directory:
        run = Run(core, args.rom, save, Path(directory), field_callback=0x081A7A31)
        try:
            for row in rows():
                if row["national_dex"] > 493 or (args.dex and row["national_dex"] not in args.dex):
                    continue
                cases.append(visit(run, cart, row))
                print(args.edition, cases[-1], flush=True)
        finally:
            core.stop()
    data = dict(
        edicao=args.edition,
        rom_sha256=hashlib.sha256(cart.rom).hexdigest(),
        save_sha256=hashlib.sha256(save.read_bytes()).hexdigest(),
        casos=cases,
    )
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
