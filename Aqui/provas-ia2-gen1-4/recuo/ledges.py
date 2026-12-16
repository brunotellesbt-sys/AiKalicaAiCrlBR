"""Triagem dos saltos verticais e das alternativas locais a pé no caso 14."""

import json, struct, sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from functools import lru_cache

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "alerta-visual-234/ia1"))
from grupos import map_headers, pointer

DIR = {56: (1, 0), 57: (-1, 0), 58: (0, -1), 59: (0, 1)}
WATER = {16, 17, 18, 19, 20, 21, 24, 25, 26, 42, 44, 45, 80, 81, 82, 83}


def field(rom, header):
    r = pointer(rom, header)
    w, h = struct.unpack_from("<II", rom, r)
    cells = struct.unpack_from(f"<{w * h}H", rom, pointer(rom, r + 12))
    fr = rom[r + 24]
    size, limit, mask = (4, 640, 511) if fr else (2, 512, 255)
    primary, secondary = (pointer(rom, pointer(rom, r + k) + 16) for k in (16, 20))

    def attr(tile):
        off = (
            primary + tile * size if tile < limit else secondary + (tile - limit) * size
        )
        return struct.unpack_from("<H", rom, off)[0] & mask

    defs = {k: attr(k) for k in set(c & 1023 for c in cells)}
    speeds = [defs[c & 1023] for c in cells]
    return w, h, cells, speeds


def graph(rom):
    headers = {(g, n): o for g, n, o in map_headers(rom)}

    @lru_cache(None)
    def get(key):
        return field(rom, headers[key])

    results = {}

    def floor(f, x, y):
        w, h, cells, attrs = f
        if 0 <= x < w and 0 <= y < h:
            i = x + y * w
            if (
                cells[i] != 1023
                and not cells[i] & 0xC00
                and attrs[i] not in WATER
                and not 56 <= attrs[i] <= 63
            ):
                return cells[i] >> 12

    def compatible(a, b):
        return (
            a is not None and b is not None and (a == b or a in (0, 15) or b in (0, 15))
        )

    for key, o in headers.items():
        cur = get(key)
        w, h, cells, attrs = cur
        jumps = [(i % w, i // w, k) for i, k in enumerate(attrs) if k in DIR]
        if not jumps:
            continue
        area = {}
        for y in range(h):
            for x in range(w):
                if (x, y) in area or floor(cur, x, y) is None:
                    continue
                queue = [(x, y)]
                for a, b in queue:
                    if (a, b) in area:
                        continue
                    area[a, b] = y * w + x
                    for dx, dy in DIR.values():
                        q = (a + dx, b + dy)
                        if q not in area and compatible(
                            floor(cur, a, b), floor(cur, *q)
                        ):
                            queue.append(q)
        edges = defaultdict(list)
        for x, y, k in jumps:
            dx, dy = DIR[k]
            pre = area.get((x - dx, y - dy))
            post = area.get((x + dx, y + dy))
            if pre is not None and post is not None:
                edges[pre, post].append([x, y, k])
        doors = defaultdict(set)
        if struct.unpack_from("<I", rom, o + 12)[0]:
            links = pointer(rom, o + 12)
            for i in range(struct.unpack_from("<I", rom, links)[0]):
                d, off, g, n = struct.unpack_from(
                    "<IiBB", rom, pointer(rom, links + 4) + 12 * i
                )
                if d not in (1, 2, 3, 4):
                    continue
                other = get((g, n))
                W, H = other[:2]
                for t in range(w if d <= 2 else h):
                    x, y, u, v = {
                        1: (t, h - 1, t - off, 0),
                        2: (t, 0, t - off, H - 1),
                        3: (0, t, W - 1, t - off),
                        4: (w - 1, t, 0, t - off),
                    }[d]
                    if compatible(floor(cur, x, y), floor(other, u, v)):
                        doors[area[x, y]].add(f"{d}:{g}.{n}")
        if struct.unpack_from("<I", rom, o + 4)[0]:
            events = pointer(rom, o + 4)
            for i in range(rom[events + 1]):
                x, y = struct.unpack_from("<HH", rom, pointer(rom, events + 8) + 8 * i)
                p = area.get((x, y), area.get((x, y + 1)))
                if p is not None:
                    doors[p].add(f"porta{i}")

        def reach(a):
            seen = {a}
            todo = [a]
            for v in todo:
                for u, k in edges:
                    if u == v and k not in seen:
                        seen.add(k)
                        todo.append(k)
            return seen

        one = []
        for a in doors:
            for b in sorted(reach(a)):
                if b in doors and a not in reach(b):
                    one.append([a, b])
        results["%d.%d" % key] = dict(
            tipo=rom[o + 23],
            direcoes=dict(Counter(k for x, y, k in jumps)),
            entradas={p: sorted(v) for p, v in doors.items()},
            saltos=[[a, b, ls] for (a, b), ls in edges.items()],
            sentido_unico=one,
        )
    return dict(mapas=len(headers), sha256=sha256(rom).hexdigest(), triagem=results)


if __name__ == "__main__":
    report = graph(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_text(json.dumps(report, indent=1) + "\n")
    print(report["mapas"], len(report["triagem"]))
    for k, v in report["triagem"].items():
        if v["sentido_unico"]:
            print(
                k,
                v["entradas"],
                v["sentido_unico"][:5],
                [(a, b, len(e), e[0]) for a, b, e in v["saltos"] if a != b],
            )
