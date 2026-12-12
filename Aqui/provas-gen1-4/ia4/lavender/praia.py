"""Check a proposed landing against the two campaign charts and the #194 route cuts."""

import gzip
import json
import struct
from collections import deque
from pathlib import Path

from alcance import Cart
from atlas_surf_geometry import atlas_position, rasterize

ROOT = Path(__file__).resolve().parents[4]
GEOMETRY = (
    ROOT
    / "docs/design/atlas-surf-layout/native-chart-connected-review/source/geometry.json.gz"
)
CUTS = {(121, 60), (122, 60), (176, 99), *((x, 74) for x in range(103, 109))}
ROUTE = [(96, 37), (96, 36), (97, 36), (97, 35), (98, 35), (99, 35), (99, 34), (99, 33)]
ORIGIN = (761, 254)
SIZE = (46, 43)
DOOR = (795, 260)
LANDING = (795, 263)
HALL = (83, 5)


def chart(data):
    # The #180 integration uses the retired first tilemap for both sets of tiles.
    def shared(offsets):
        pointers = {struct.unpack_from("<I", data, p)[0] - 0x08000000 for p in offsets}
        assert len(pointers) == 1
        return pointers.pop()

    tiles = shared([0x17A0B4, 0x17A48C, 0x17AA40, 0x17AE10])
    tilemap = shared([0x17A0B0, 0x17A490, 0x17AA3C, 0x17AE0C])
    assert (tiles, tilemap) == (0x915CB8, 0x9EA918)
    details = [data[off : off + 224 * 224] for off in (0x9098B4, 0x9DABE8)]
    assert details[0] == details[1]

    def pixel(x, y):
        cell = (y // 8 + 3) * 32 + x // 8 + 1
        entry = struct.unpack_from("<H", data, tilemap + 2 * cell)[0]
        u = 7 - x % 8 if entry & 1024 else x % 8
        v = 7 - y % 8 if entry & 2048 else y % 8
        byte = data[tiles + 32 * (entry & 1023) + 4 * v + u // 2]
        return 16 * (entry >> 12) + ((byte >> (4 * (u % 2))) & 15)

    ink = {(x, y) for y in range(112) for x in range(224) if pixel(x, y) == 2}
    assert CUTS <= ink and ROUTE[0] in ink
    samples = []
    for x, y in [*ROUTE[1:], (99, 32)]:
        expected = 3 if y == 32 else 1
        detail = [details[0][224 * (2 * y + i) + x] for i in (0, 1)]
        assert pixel(x, y) == expected and detail == [expected * 17] * 2
        samples.append([x, y, expected, *detail])
    return ink, samples


def distance(allowed, first, last):
    seen = {first}
    queue = deque([(first, 0)])
    while queue:
        (x, y), steps = queue.popleft()
        if (x, y) == last:
            return steps
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in allowed and p not in seen:
                seen.add(p)
                queue.append((p, steps + 1))
    raise AssertionError((first, last))


def check(data):
    ink, samples = chart(data)
    new = rasterize(ink | set(ROUTE)) - rasterize(ink)
    trimmed = ink - CUTS
    assert new == rasterize(trimmed | set(ROUTE)) - rasterize(trimmed)
    assert len(new) == 336
    # Bridge the one-row margin of the last six-wide atlas cell.
    edge = {(x, 264) for x in range(793, 799)}
    water = new | edge
    shore = {(x, y) for x in range(793, 799) for y in range(261, 264)}
    assert len(water) == 342 and water.isdisjoint(shore)
    assert {atlas_position((0, 0), p) for p in shore | {DOOR}} == {(99, 32)}
    assert {atlas_position((0, 0), p) for p in edge} == {(99, 33)}
    assert all((x, 296) in water for x in range(769, 775))
    plan = json.loads(gzip.decompress(GEOMETRY.read_bytes()))
    bounds = {
        tuple(row["origin"]) + (row["width"], row["height"]): row["name"]
        for row in plan["chunks"]
    }
    assert bounds[768, 297, 8, 6] == "JourneyAtlasSea000"
    assert bounds[793, 297, 25, 25] == "JourneyAtlasScene000"
    left, top = ORIGIN
    right, bottom = left + SIZE[0], top + SIZE[1]
    for x, y, w, h in bounds:
        assert x >= right or y >= bottom or x + w <= left or y + h <= top
    # The camera can cross the south seam into Sea000. It must miss Scene000.
    for x, y in water | shore | {DOOR}:
        assert left <= x - 8 and x + 8 < right and top <= y - 5 and y < bottom
        assert x + 8 < 793 or y + 5 < 297
    first = (771, 296)
    last = (795, 264)
    steps = distance(water, first, last)
    assert distance(water, last, first) == steps
    assert distance(shore, LANDING, (795, 261)) == 2
    cart = Cart(data)
    warps = cart.room(HALL)[3]
    assert [w[:2] + w[3:] for w in warps] == [
        (14, 19, 0, 36, 92),
        (4, 4, 0, 15, 97),
        (17, 16, 0, 16, 97),
    ]
    for i, w in enumerate(warps):
        back = cart.room((w[5], w[4]))[3][w[3]]
        assert back[3:] == (i, 5, 83)
    return {
        "route": ROUTE,
        "chart_samples": samples,
        "extra_water_cells": len(new),
        "margin_cells": len(edge),
        "origin": ORIGIN,
        "dimensions": SIZE,
        "from_sea000": first,
        "last_surf": last,
        "water_steps_each_way": steps,
        "first_dry": LANDING,
        "door": DOOR,
        "return_to": (795, 261),
        "hall": HALL,
        "current_warps": warps,
    }
