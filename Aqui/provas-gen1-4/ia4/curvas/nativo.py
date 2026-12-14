"""Walk the changed corners, reopen saves and check the eleven adjoining waterways."""

import argparse
import ctypes
import json
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [
    str(ROOT / "mods/hoenn/gen1-4-curvas-praia"),
    str(HERE.parent / "fachadas"),
]
from curvas import EDITIONS, ISLANDS, NE, NW, SAND, digest, install

# isort: split
from circuito import loaded, walk
from fachadas import caves, header, pointer, terrain
from teste import at, paddle, place, play, screen

# Direction of the connection on the island, with entry and exit buttons.
MOVES = {
    1: ("up", "down"),
    2: ("down", "up"),
    3: ("right", "left"),
    4: ("left", "right"),
}


def layout(data, room):
    return pointer(data, header(data, room))


def crossings(data, n, room, points):
    # Pick the passable crossing closest to a changed tile on each connection.
    w, h, grid, _, _ = terrain(data, room)
    links = pointer(data, header(data, room) + 12)
    entries = pointer(data, links + 4)
    for i in range(struct.unpack_from("<I", data, links)[0]):
        d, off, group, number = struct.unpack_from("<IiBB", data, entries + 12 * i)
        other = group, number
        base = layout(data, other)
        width, height = struct.unpack_from("<II", data, base)
        tiles = pointer(data, base + 12)
        ox, oy = {1: (off, h), 2: (off, -height), 3: (-width, off), 4: (w, off)}[d]
        candidates = []
        for j in range(width if d <= 2 else height):
            before = {1: (j, 0), 2: (j, height - 1), 3: (width - 1, j), 4: (0, j)}[d]
            after = {
                1: (j + off, h - 1),
                2: (j + off, 0),
                3: (0, j + off),
                4: (w - 1, j + off),
            }[d]
            x, y = before
            tile = struct.unpack_from("<H", data, tiles + 2 * (y * width + x))[0]
            if tile == grid.get(after) == 0x112B:
                dist = min(abs(x + ox - u) + abs(y + oy - v) for u, v in points)
                candidates.append((dist, before, after))
        _, start, end = min(candidates)
        apron = {
            (x - ox, y - oy): grid[x, y]
            for x, y in points
            if (0 <= x - ox < width and -7 <= y - oy < height + 7)
            or (0 <= y - oy < height and -7 <= x - ox < width + 7)
        }
        yield f"{n:02}-{i}", other, start, end, MOVES[d], apron


def check_neighbor(run, data, other, start, apron):
    at(run, other, start, True)
    c = run.c
    assert c.read32(0x02001AA0) == 0x08000000 + layout(data, other)
    stride = c.read32(0x03002610)
    base = c.read32(0x03002618)
    for (x, y), expected in apron.items():
        actual = c.read16(base + 2 * ((y + 7) * stride + x + 7))
        assert actual == expected, (other, x, y, hex(expected), hex(actual))


def seams(game, data, out):
    report = []
    for n in ISLANDS:
        room = caves()[n]
        grid = terrain(data, room)[2]
        points = [p for p, t in grid.items() if t in (NW, NE)]
        assert len(points) == 6
        for tag, other, start, end, (go, back), apron in crossings(
            data, n, room, points
        ):
            print(tag, other, room, start, end, apron, flush=True)
            place(game, other, start)
            check_neighbor(game, data, other, start, apron)
            screen(game.c).save(out / f"{tag}-vizinho.png")
            paddle(game, go, 1)
            game.c.frames(40, 0)
            at(game, room, end, True)
            loaded(game, data, room)
            screen(game.c).save(out / f"{tag}-ilha.png")
            paddle(game, back, 1)
            game.c.frames(40, 0)
            check_neighbor(game, data, other, start, apron)
            screen(game.c).save(out / f"{tag}-volta.png")
            report.append([other, start, room, end, len(apron)])
    assert len(report) == 11
    return report


def corners(core, before, after, save, tmp, out):
    data = after.read_bytes()
    old = before.read_bytes()
    records = []
    for n in ISLANDS:
        room = caves()[n]
        grid = terrain(data, room)[2]
        original = terrain(old, room)[2]
        for side, tile, direction in [("oeste", NW, "right"), ("leste", NE, "left")]:
            points = sorted(
                [p for p, t in grid.items() if t == tile], key=lambda p: -p[1]
            )
            assert len(points) == 3 and all(original[p] == SAND for p in points)
            tag = f"{n:02}-{side}"
            print(tag, points, flush=True)
            seed = tmp / "initial.sav"
            with play(core, before, save, tmp) as game:
                place(game, room, points[0])
                at(game, room, points[0])
                initial = game.save_continue(seed)
                loaded(game, old, room)
                screen(core).save(out / f"{tag}-anterior.png")
            with play(core, after, seed, tmp) as game:
                at(game, room, points[0])
                loaded(game, data, room)
                screen(core).save(out / f"{tag}-continue.png")
                for point in points[1:]:
                    walk(game, room, grid, direction, 1)
                    walk(game, room, grid, "up", 1)
                    at(game, room, point)
                final = game.save_continue(tmp / "new.sav")
                at(game, room, points[-1])
                loaded(game, data, room)
                screen(core).save(out / f"{tag}-nova.png")
                records.append([room, points, initial, final])
    return records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ed", choices=EDITIONS)
    for name in ["parent", "bridge", "output"]:
        p.add_argument(name, type=Path)
    args = p.parse_args()
    name = f"Pokemon-Journey-Gen1-4-{args.ed}.gba"
    before = args.parent / name
    after = ROOT / "roms" / name
    data = after.read_bytes()
    assert install(before.read_bytes(), args.ed) == data
    out = args.output / args.ed / "curvas"
    out.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    save = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.ed.lower() + "-24-insignias.sav")
    )
    report = {"parent": digest(before.read_bytes()), "rom_sha256": digest(data)}
    with TemporaryDirectory() as td:
        tmp = Path(td)
        with play(core, after, save, tmp) as game:
            report["connections"] = seams(game, data, out)
        report["corners"] = corners(core, before, after, save, tmp, out)
    (out / "resultados.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
