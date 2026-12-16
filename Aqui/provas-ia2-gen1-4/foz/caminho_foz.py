"""Caminho limitado à margem editada, às duas salas novas e ao primeiro recife aberto."""

import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "provas-gen1-4/ia3/rota114"))
from costa import DIRECTION, REVERSE, RIVER, Coast


def edited(pos):
    if pos is None:
        return False
    group, no, x, y = pos
    return (
        (group, no) == (96, 7)
        and 0 <= x < 63
        and 0 <= y < 32
        or (group, no) == (96, 8)
        and 0 <= x < 7
        and 0 <= y < 31
        or (group, no, x) == (0, 29, 0)
        and 16 <= y <= 18
        or (group, no, y) == (92, 69, 0)
        and 2 <= x <= 5
    )


def paths(c):
    queue = deque([RIVER])
    paths = {RIVER: ""}
    edges = []
    while queue:
        pos = queue.popleft()
        for key in DIRECTION:
            dest = c.adjacent(pos, key)
            if not edited(dest) or c.word(dest) & 0xFC00 != 0x1000:
                continue
            c.step(pos, key)
            edges.append((pos, key, dest))
            if dest not in paths:
                paths[dest] = paths[pos] + key
                queue.append(dest)
    return paths, edges


def route(c, lane=3):
    paths_, _ = paths(c)
    path = paths_[92, 69, lane, 0]
    assert path.startswith("DL")
    if lane == 4:
        path = "DDLU" + path[2:]
        # Passar entre os mapas em cada abertura, sem sair da faixa editada.
        p = RIVER
        for i, key in enumerate(path, 1):
            p = c.step(p, key)
            if p == (96, 8, 1, 0):
                path = path[:i] + "RUD" * 4 + "LLLL" + path[i:]
                break
        else:
            raise ValueError("Entrada do canal ausente")
        path += "UDRUDL"
    else:
        path += "LUDR"
    return path + "".join(REVERSE[k] for k in reversed(path))


if __name__ == "__main__":
    c = Coast((Path(sys.argv[1]) / "Pokemon-Journey-Gen1-4-Normal.gba").read_bytes())
    paths_, edges = paths(c)
    print(len(paths_), len(edges))
    missing = [
        (96, r, x, y)
        for r, w, h in [(7, 63, 32), (8, 7, 31)]
        for y in range(h)
        for x in range(w)
        if c.word((96, r, x, y)) & 0xFC00 == 0x1000 and (96, r, x, y) not in paths_
    ]
    print("sem acesso", len(missing), missing[:12])
    path = route(c)
    print(len(path), path)
    pos = RIVER
    for n, k in enumerate(path, 1):
        old = pos
        pos = c.step(pos, k)
        if n % 10 == 0 or pos[:2] != old[:2]:
            print(n, pos)
