"""Check the compiled shore, both upper corners and the loop around the mountain."""

import gzip
import json
import struct
from collections import deque

from cavernas import patch
from costa_teste import BEACH, ENTRY, ORIGIN, SIZE
from PIL import Image
from praia import GEOMETRY
from testar import place, screen

CORNERS = {"noroeste": (32, 11), "nordeste": (36, 11)}


def terrain(rom, beach=BEACH):
    layout = patch.ptr(rom, patch.header(rom, *beach))
    w, h = struct.unpack_from("<II", rom, layout)
    assert SIZE == (w, h)
    start = patch.ptr(rom, layout + 12)
    return {
        (i % w, i // w): block
        for i, block in enumerate(struct.unpack_from(f"<{w * h}H", rom, start))
    }


def audit(blocks):
    # Derive land from the built map, independently of the island template.
    sand = {
        p
        for p, t in blocks.items()
        if t
        in (
            0x310C,
            0x310D,
            0x310E,
            0x3114,
            0x3115,
            0x3116,
            0x311C,
            0x311D,
            0x311E,
            0x3125,
            0x3126,
            0x312D,
            0x312E,
        )
    }
    rock = {p for p, t in blocks.items() if t == 0x30A9 or 0x460 <= t < 0x4C0}
    assert len(rock) == 81 and blocks[ENTRY] == 0x30A9
    assert {p for p in rock if not blocks[p] & 0xC00} == {ENTRY}
    # Two continuous dry tiles even at the diagonals. A passable door alone
    # is not sufficient. Reject both exposed rock and wrong corner artwork.
    for x, y in rock:
        for u in range(x - 2, x + 3):
            for v in range(y - 2, y + 3):
                assert (u, v) in rock or (u, v) in sand, ("missing sand", x, y, u, v)
    for y, (left, right, west, east) in enumerate(
        [
            (32, 36, 0x498, 0x49A),
            (31, 37, 0x498, 0x49A),
            (30, 38, 0x498, 0x49A),
            (29, 39, 0x498, 0x49A),
            (29, 39, 0x4A0, 0x4A2),
            (29, 39, 0x4A0, 0x4A2),
            (29, 39, 0x4A8, 0x4AA),
            (30, 38, 0x4A8, 0x4AA),
            (31, 37, 0x4A8, 0x4AA),
        ],
        11,
    ):
        assert (blocks[left, y], blocks[right, y]) == (west, east)
        assert all((x, y) in rock for x in range(left, right + 1))
    # No isolated patches of sand or inaccessible strips.
    queue = deque([(34, 22)])
    visited = set()
    while queue:
        p = queue.popleft()
        if p not in sand or p in visited:
            continue
        visited.add(p)
        x, y = p
        queue.extend([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)])
    assert visited == sand and len(sand) == 161
    water = {p for p, t in blocks.items() if t == 0x112B}
    assert len(water) == 342
    w, h = SIZE
    left, top = ORIGIN
    for row in json.loads(gzip.decompress(GEOMETRY.read_bytes()))["chunks"]:
        x, y = row["origin"]
        assert (
            x >= left + w
            or y >= top + h
            or x + row["width"] <= left
            or y + row["height"] <= top
        )
    for x, y in sand | water | {ENTRY}:
        assert 8 <= x < w - 8 and y >= 5
        assert x + left + 8 < 793 or y + top + 5 < 297
    return {
        "mountain": len(rock),
        "connected_sand": len(sand),
        "water": len(water),
        "origin": ORIGIN,
        "size": SIZE,
        "door": ENTRY,
        "corners": CORNERS,
    }


def negative_checks(rom, beach=BEACH):
    grid = terrain(rom, beach=beach)
    stats = audit(grid)
    for x, y in CORNERS.values():
        for pos, wrong in [((x, y), 0x475), ((x, y - 1), 0x152B)]:
            try:
                audit({**grid, pos: wrong})
            except AssertionError:
                continue
            raise AssertionError(("missed a broken corner", pos, wrong))
    return stats


def lap(run, tmp, out, beach=BEACH):
    # Start in front of the door. Only controller input until we return there.
    points = [
        ("left", 6, (28, 20), None),
        ("up", 5, (28, 15), "oeste"),
        ("up", 3, (28, 12), None),
        ("right", 1, (29, 12), None),
        ("up", 1, (29, 11), "noroeste"),
        ("up", 2, (29, 9), None),
        ("right", 5, (34, 9), "norte"),
        ("right", 5, (39, 9), None),
        ("down", 2, (39, 11), "nordeste"),
        ("down", 1, (39, 12), None),
        ("right", 1, (40, 12), None),
        ("down", 3, (40, 15), "leste"),
        ("down", 5, (40, 20), None),
        ("left", 6, (34, 20), None),
    ]
    saved = {}
    for direction, n, pos, label in points:
        run.walk(direction, n)
        if label in CORNERS:
            saved[label] = run.save_continue(tmp / (label + ".sav"))
        assert (run.location(), run.position()) == (beach, pos)
        assert run.unlocked() and not run.c.read8(0x02001560) & 8
        if label:
            run.c.frames(90, 0)
            screen(run.c).save(out / (label + ".png"))
    run.press(64, hold=1, wait=16)
    assert run.position() == (34, 20)
    screen(run.c).save(out / "frente.png")
    return {"steps": sum(n for _, n, _, _ in points), "saves": saved}


def panorama(run, out, *, full=False, beach=BEACH):
    # 210 warp frames + 174 idle = three 128-frame tide cycles. Keep the
    # same phase across the seam between adjacent camera shots.
    # Assemble native frames without painting over any terrain. Each avatar is
    # replaced by the same coordinates from a second camera three steps west.
    run.c.frames(32, 0)
    left, top, width, height = (0, 0, *SIZE) if full else (23, 5, 24, 20)
    sheet = Image.new("RGB", (width * 16, height * 16))
    for y in range(top, top + height, 8):
        for x in range(left, left + width, 12):
            u, v = min(x + 6, SIZE[0] - 1), y + 4
            a = 112 + 16 * (x - u)
            place(run, beach, (u, v))
            run.c.frames(174, 0)
            frame = screen(run.c).crop((a, 8, a + 192, 136))
            place(run, beach, (u - 3, v))
            run.c.frames(174, 0)
            frame.paste(screen(run.c).crop((152, 48, 184, 104)), (104 - a, 40))
            sheet.paste(frame, ((x - left) * 16, (y - top) * 16))
    if full:
        sheet.save(out / "mapa.png")
    else:
        sheet.resize((1152, 960), Image.Resampling.NEAREST).save(out / "panorama.png")
