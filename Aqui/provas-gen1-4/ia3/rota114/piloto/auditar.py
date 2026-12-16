"""Read only the two river proposals, their index entries and their Atlas pixels."""

from collections import Counter, deque
from hashlib import sha256
import json
from pathlib import Path
from struct import iter_unpack, unpack_from
from runpy import run_path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from costa import Coast, DIRECTION
from foz import local_path

ROOT = HERE.parents[4]
SCOPE = run_path(str(HERE / "montar.py"))
ART = ROOT / "mods/hoenn/gen1-4-lavender-lunar/mapa.png"
ART_SHA = "b906f34776341fe62d6e68da4d12ee7ba4a743a94a00213d919d5f3cd06a30c5"


def inspect(ed, folder):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    parent = (ROOT / "roms" / name).read_bytes()
    data = (folder / name).read_bytes()
    assert sha256(parent).hexdigest() == SCOPE["PARENT"][ed]
    assert sha256(data).hexdigest() == SCOPE["PILOT"][ed]
    old, now = Coast(parent), Coast(data)
    assert sha256(ART.read_bytes()).hexdigest() == ART_SHA
    with Image.open(ART) as image:
        assert image.size == (1120, 560)
        chart = image.convert("RGB")

    def paint(points):
        return dict(
            sorted(
                Counter("%02x%02x%02x" % chart.getpixel((x * 5, y * 5)) for x, y in points).items()
            )
        )

    # #259 proposed a 71 x 32 rectangle in place of 8 x 32.
    # Check the 63 extra columns against every indexed rectangle, without
    # opening an emulator or walking any map outside the edit.
    pos = old.pointer(0x150060)
    index = parent[pos : pos + 533 * 8]
    assert now.pointer(0x150060) == pos and data[pos : pos + len(index)] == index
    chunks = list(iter_unpack("<HhhBB", index))
    [(key, left, top, w, h)] = [c for c in chunks if c[0] == 0x5F43]
    assert (w, h) == (8, 32)

    def overlaps(x, y, w, h):
        return [
            (k, max(x, u), max(y, v))
            for k, u, v, a, b in chunks
            if x < u + a and u < x + w and y < v + b and v < y + h
        ]

    conflicts = overlaps(left + 8, top, 63, 32)
    # Exact integer arithmetic from janela.s in #259 for the three rows.
    reference = (ROOT / "Aqui/provas-ia2-gen1-4/piloto-rio-114/janela.s").read_bytes()
    assert (
        sha256(reference).hexdigest()
        == "438606a6d57ec54ab7fd422dee6f3cfbe7ffe349ebdb9ab1e8bee65cce494d24"
    )
    rows = []
    for y in (17, 18, 19):
        pts = [
            (13 + ((4 if y == 17 else 3) * i + 32) // 64, 70 + (6 * i + 32) // 64)
            for i in range(64)
        ]
        rows.append(
            dict(
                row=y,
                start=pts[0],
                end=pts[-1],
                pixels=paint(pts),
                north_south_drift=sum(a[1] != b[1] for a, b in zip(pts, pts[1:])),
            )
        )

    # The alternative map is a local header. It is not a new Atlas chunk.
    # Only old link arrays can point to the added strip from the two entrances.
    for m, side in [(29, 3), (30, 2)]:
        assert now.layout(0, m)[3] == old.layout(0, m)[3] + [(side, 0, 96, 7)]
    assert now.layout(96, 7)[3] == [(4, 0, 0, 29), (1, 0, 0, 30)]
    assert old.layout(95, 67) == now.layout(95, 67)
    assert old.pointer(0x17B184) == now.pointer(0x17B184)
    orig = old.pointer(0x17B180)
    table = now.pointer(0x17B180)
    assert data[table : table + 149 * 12] == parent[orig : orig + 149 * 12]

    def gps(key, x, y):
        for i in range(150):
            q, k, w, h = unpack_from("<IHHH", data, table + i * 12)
            if k != key:
                continue
            assert 0 <= x < w and 0 <= y < h
            return unpack_from("<BB", data, now.pointer(0x17B184) + 2 * (q + x + y * w))
        raise ValueError(key)

    cells = {(x, y): now.word((96, 7, x, y)) for y in range(40) for x in range(40)}
    wet = {xy for xy, v in cells.items() if v & 0xFC00 == 0x1000}
    todo = deque([(39, 16)])
    seen = {(39, 16)}
    seams = []
    motion = Counter()
    while todo:
        x, y = todo.popleft()
        u, v = gps(0x6007, x, y)
        for direction, (_, dx, dy) in DIRECTION.items():
            end = x + dx, y + dy
            if end in cells and end not in wet:
                continue
            dest = now.adjacent((96, 7, x, y), direction)
            if dest is None or now.word(dest) & 0xFC00 != 0x1000:
                continue
            now.step((96, 7, x, y), direction)
            g, m, a, b = dest
            xx, yy = gps(g * 256 + m, a, b)
            assert (xx - u, yy - v) in ((0, 0), (dx, dy)), (x, y, direction, u, v, xx, yy)
            motion["move" if (xx, yy) != (u, v) else "still"] += 1
            if (g, m) != (96, 7):
                seams.append([x, y, m, a, b, u, v, xx, yy])
            elif end not in seen:
                seen.add(end)
                todo.append(end)
    assert seen == wet, (len(seen), len(wet), sorted(wet - seen)[:5])
    assert {(m, a, b) for _, _, m, a, b, *_ in seams} == {(29, 0, y) for y in (16, 17, 18)} | {
        (30, 0, 0)
    }
    boulders = {(x, y) for (x, y), word in cells.items() if word & 1023 == 0x348}
    pieces = {
        (x + a, y + b): 0x748 + a + 8 * b for x, y in boulders for a in (0, 1) for b in (0, 1)
    }
    assert len(pieces) == 4 * len(boulders) == 56
    assert pieces == {
        xy: v for xy, v in cells.items() if (v & 1023) in (0x348, 0x349, 0x350, 0x351)
    }
    return dict(
        parent=sha256(parent).hexdigest(),
        pilot=sha256(data).hexdigest(),
        atlas=ART_SHA,
        index_sha=sha256(index).hexdigest(),
        rectangles=len(chunks),
        sea211=dict(
            origin=[left, top],
            indexed=[8, 32],
            extra_cells=63 * 32,
            overlapping_rectangles=conflicts,
            rows=rows,
        ),
        estuary=dict(
            water=len(seen),
            boulders=len(boulders),
            edges=motion,
            pixels=paint([gps(0x6007, x, y) for x, y in wet]),
            seams=sorted(seams),
            local_steps=len(local_path(now)),
        ),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    result = {ed: inspect(ed, Path(sys.argv[1])) for ed in ("Normal", "Hard")}
    print(json.dumps(result, indent=2))
