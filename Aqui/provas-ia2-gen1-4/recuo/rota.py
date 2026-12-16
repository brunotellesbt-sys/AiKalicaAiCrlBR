"""Caminhos entre as duas extremidades depois das aberturas. Só andar em solo."""

from recuo import *
from ledges import field, WATER
from collections import deque

VECTORS = ((1, 0, RIGHT), (-1, 0, LEFT), (0, -1, UP), (0, 1, DOWN))


def plan(rom, n, source, target):
    head = M["map_header"](rom, n)
    w, h, cells, attrs = field(rom, head)
    ev = M["pointer"](rom, head + 4)
    obj = M["pointer"](rom, ev + 4)
    actors = set()
    for i in range(rom[ev]):
        actors.add(struct.unpack_from("<HH", rom, obj + 24 * i + 4))
    q = deque([source])
    prev = {source: None}
    while q:
        x, y = q.popleft()
        if (x, y) == target:
            break
        for dx, dy, k in VECTORS:
            a = x + dx
            b = y + dy
            if not 0 <= a < w or not 0 <= b < h or (a, b) in prev or (a, b) in actors:
                continue
            i = b * w + a
            if cells[i] & 0xC00 or attrs[i] in WATER or 56 <= attrs[i] <= 63:
                continue
            l = cells[i] >> 12
            r = cells[y * w + x] >> 12
            if l != r and l not in (0, 15) and r not in (0, 15):
                continue
            prev[a, b] = ((x, y), k)
            q.append((a, b))
    steps = []
    while target != source:
        p, k = prev[target]
        steps.append((k, *target))
        target = p
    return list(reversed(steps))


def trainers(g, rom, n):
    ev = M["pointer"](rom, M["map_header"](rom, n) + 4)
    obj = M["pointer"](rom, ev + 4)
    for i in range(rom[ev]):
        actor = obj + 24 * i
        if not rom[actor + 12]:
            continue
        func = M["pointer"](rom, actor + 16)
        assert rom[func] == 0x5C
        flag = 0x500 + struct.unpack_from("<H", rom, func + 3)[0]
        addr = g.c.read32(0x030052CC) + 0x1E30 + flag // 8
        g.c.write8(addr, g.c.read8(addr) | (1 << (flag % 8)))
        assert g.flag(flag)


def travel(core, ed, folder, out, n):
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    out.mkdir(exist_ok=True, parents=True)
    rom = (folder / name).resolve()
    data = rom.read_bytes()
    with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as z:
        save = z.read("A/lilycove.sav")
    startpos, endpos = ((22, 79), (27, 38)) if n == 30 else ((0, 10), (119, 0))
    steps = plan(data, n, startpos, endpos)
    tag = "rota" + str(n + 85)
    print(tag, len(steps), flush=True)
    with TemporaryDirectory() as tmp:
        seed = Path(tmp) / "origem.sav"
        seed.write_bytes(save)
        g = load(core, rom, out, seed)
        try:
            g.meta["rom"] = digest(rom)
            trainers(g, data, n)
            g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x5A, 7)
            g.c.write16(g.c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 900)
            if n == 30:
                start(g, (0, 3), 22, 0, False)
                cold(g, tag + "-origem")
                move(g, UP, 22, 79, (0, 30))
            else:
                start(g, (0, 33), 79, 10, False)
                cold(g, tag + "-origem")
                move(g, RIGHT, 0, 10, (0, 38))
            photo(g, tag + "-entrada")
            before = g.progress()
            backward = []
            gaps = {
                (x, y) for m, x, y, _, val in M["ledges"]() if m == n and val == 0x3001
            }
            for key, x, y in steps:
                backward.append(
                    ({UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}[key], *g.position())
                )
                move(g, key, x, y)
                if (x, y) in gaps:
                    photo(g, tag + f"-passagem-{x}")
                    gaps.remove((x, y))
            assert not gaps, gaps
            photo(g, tag + "-chegada")
            if n == 38:
                move(g, UP, 19, 39, (0, 37))
                cold(g, tag + "-destino")
                move(g, DOWN, 119, 0, (0, 38))
            else:
                cold(g, tag + "-destino")
            for key, x, y in reversed(backward):
                move(g, key, x, y)
            if n == 30:
                move(g, DOWN, 22, 0, (0, 3))
            else:
                move(g, LEFT, 79, 10, (0, 33))
            cold(g, tag + "-volta")
            assert g.progress() == before
            (out / (tag + ".json")).write_text(json.dumps(g.meta, indent=1) + "\n")
        except Exception:
            photo(g, tag + "-erro")
            print(g.position(), g.actors(), len(g.meta["passos"]), flush=True)
            raise
        finally:
            core.stop()


if __name__ == "__main__":
    lib, folder, out, ed, *numbers = sys.argv[1:]
    c = ctypes.CDLL(lib)
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    for n in numbers or [30, 38]:
        travel(c, ed, Path(folder), Path(out) / ed, int(n))
