"""Projetar no mapa vizinho a orla já desenhada na margem sem conexão."""

from collections import defaultdict
from pathlib import Path
from runpy import run_path
from struct import unpack

reefs = run_path(
    str(Path(__file__).resolve().parents[1] / "gen1-4-mar-aberto/recifes.py")
)
ROCK = {0x1643, 0x15F9}
SIDES = ("up", "down", "left", "right")


def bands(game):
    from campanha import terrain

    bg = reefs["background"](game.data)
    maps = {}
    keys = {id: k for k, id in game.ids.items()}
    for k, lid in game.lids.items():
        w, h, grid, rim, _, _ = terrain(game.data, game.layouts[lid])
        stone = int.from_bytes(rim[:2], "little")
        if stone not in ROCK or rim != rim[:2] * (len(rim) // 2):
            continue
        maps[k] = (w, h, unpack(f"<{w*h}H", grid), stone)
    links = defaultdict(list)
    for k, (w, h, _, _) in maps.items():
        for e in game.map(k)["connections"] or []:
            j = keys[e["map"]]
            if e["direction"] not in SIDES:
                continue
            a, b = terrain(game.data, game.layouts[game.lids[j]])[:2]
            off = e["offset"]
            x, y = {
                "up": (off, -b),
                "down": (off, h),
                "left": (-a, off),
                "right": (w, off),
            }[e["direction"]]
            links[k].append((j, x, y, a, b))

    def free(k, x, y):
        return not any(u <= x < u + a and v <= y < v + b for _, u, v, a, b in links[k])

    out = set()
    for k, (w, h, grid, stone) in maps.items():
        for j, u, v, a, b in links[k]:
            if (
                j not in maps
                or maps[j][3] != stone
                or (k, -u, -v, w, h) not in links[j]
            ):
                continue
            # A margem do mapa de origem e o canal vizinho compartilham
            # uma linha. Projetar somente os dois prolongamentos dessa linha.
            vertical = u == w or u == -a
            for start, delta in ((-1, -1), (b if vertical else a, 1)):
                for i in range(start, start + 7 * delta, delta):
                    x, y = (
                        (0 if u == w else a - 1, i)
                        if vertical
                        else (i, 0 if v == h else b - 1)
                    )
                    X, Y = u + x, v + y
                    tx, ty = (
                        (w - 1 if u == w else 0, Y)
                        if vertical
                        else (X, h - 1 if v == h else 0)
                    )
                    if not (0 <= tx < w and 0 <= ty < h):
                        continue
                    if grid[ty * w + tx] & 0xFC00 != 0x1000 or (tx, ty) in bg[k]:
                        continue
                    if not free(k, X, Y) or not free(j, x, y):
                        continue
                    out.add((j, x, y))
    return out
