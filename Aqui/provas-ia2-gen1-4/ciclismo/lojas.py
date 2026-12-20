"""mGBA. Acelerar as batalhas alterando só o combatente ativo do jogador."""

from collections import deque
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
import sys, ctypes, struct

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-fire-emerald"))
from provar import FireRun, SAVE1
from build_gen1_4_good_rod import pointer, map_header

ed = sys.argv[4]
roms = Path(sys.argv[2])
folder = Path(sys.argv[3]) / ed
folder.mkdir(exist_ok=True, parents=True)
c = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
c.image.restype = ctypes.c_void_p
c.read32.restype = ctypes.c_uint32
seed = folder / "primeiro.sav"
with ZipFile(ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip") as z:
    seed.write_bytes(z.read(ed + "/2/RED/jogo.sav"))
rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
g = FireRun(c, rom.resolve(), seed, folder, 0x081A7A31)


def photo(name):
    Image.frombytes(
        "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
    ).convert("RGB").save(folder / (name + ".png"))


def setflag(n, on):
    at = c.read32(SAVE1) + 0x1E30 + n // 8
    m = 1 << (n % 8)
    c.write8(at, (c.read8(at) & ~m) | (m if on else 0))


def badges(num):
    for i, flag in enumerate((0xB5D, 0xB5E, 0xB5F, 0x1AB0, 0x1AB1, 0x1040)):
        setflag(flag, i < num)


def walk(k, goal):
    if g.location() != k:
        g.warp(k, *((3, 7) if k == (10, 1) else (5, 7)))
        photo("entrada-" + str(k[0]))
    data = rom.read_bytes()
    head = map_header(data, k[0] * 256 + k[1])
    lay = pointer(data, head)
    w, h = struct.unpack_from("<II", data, lay)
    first = pointer(data, lay + 12)
    events = pointer(data, head + 4)
    actors = pointer(data, events + 4)
    blocked = {
        struct.unpack_from("<hh", data, actors + 24 * i + 4)
        for i in range(data[events])
    }
    queue = deque([(g.position(), [])])
    while queue:
        point, path = queue.popleft()
        if point == goal:
            break
        x, y = point
        if point in blocked or x < 0 or x >= w or y < 0 or y >= h - 1:
            continue
        blocked.add(point)
        if struct.unpack_from("<H", data, first + 2 * (w * y + x))[0] & 0xC00:
            continue
        for dx, dy, button in [(0, -1, 64), (1, 0, 16), (0, 1, 128), (-1, 0, 32)]:
            step = (x + dx, y + dy)
            queue.append((step, path + [(step, button)]))
    else:
        raise AssertionError((k, g.position(), goal))
    for step, button in path:
        for _ in range(3):
            g.press(button, 2, 32)
            if g.position() == step:
                break
        assert g.position() == step and g.location() == k and g.unlocked(), (
            k,
            step,
            g.position(),
        )


def visit(k, x, y, face):
    walk(k, (x, y))
    g.press(face, 2, 19)
    g.press(1, 2, 80)


def stats():
    print(
        "stats",
        g.position(),
        g.visible(),
        hex(c.read32(0x30067D8)),
        g.unlocked(),
        c.read16(0x2001504),
        c.read16(0x2001506),
        c.read16(0x200081A),
        hex(g.var(0x409D)),
        hex(g.var(0x40A1)),
        hex(c.read32(0x30067DC)),
        hex(c.read8(0x2000148)),
        flush=True,
    )


def clear():
    for i in range(20):
        if g.unlocked():
            return
        g.press(1, 2, 40)
    stats()
    raise AssertionError()


def qty():
    base = c.read32(SAVE1)
    mask = c.read16(c.read32(0x030052D0) + 0xB4)
    return sum(
        c.read16(t + 2) ^ mask
        for t in range(base + 0x560, base + 0xF10, 4)
        if c.read16(t) == 144
    )


def stuff():
    # Preencher somente o bolso de itens na cópia descartável.
    key = c.read16(c.read32(0x030052D0) + 0xB4)
    base = c.read32(SAVE1)
    assert c.read32(0x2006B74) == base + 0x560
    for off in range(0x560, 0xF10, 4):
        c.write16(base + off, 13)
        c.write16(base + off + 2, key ^ 1)


def battle(tag, boss):
    seen = {}
    for i in range(600):
        if c.read32(0x30067D8) == 0x80853FD:
            p = 0x20003D4
            mon = c.read16(p + 140)
            if mon and c.read16(p + 140 + 42):
                seen[mon] = c.read8(p + 140 + 44)
                c.write16(p + 46, 999)
                c.write16(p + 42, 999)
                for j in range(2, 12, 2):
                    c.write16(p + j, 999)
                c.write8(p + 44, 100)
                c.write16(p + 12, 332)
                c.write8(p + 37, 25)
            if i == 45:
                photo(tag + "-batalha")
        g.press(1, 2, 16)
        if g.unlocked() and i > 8:
            break
    photo(tag + "-fim")
    print(tag, seen, qty(), i, flush=True)
    stats()
    assert len(seen) == 3 + boss and g.unlocked()


def run():
    for house, (k, vr, places) in enumerate(
        (
            (
                (10, 1),
                0x409D,
                [
                    (2, 6, 64),
                    (3, 7, 32),
                    (4, 7, 16),
                    (4, 5, 16),
                    (7, 6, 64),
                    (8, 7, 16),
                    (9, 5, 64),
                ],
            ),
            (
                (41, 6),
                0x40A1,
                [
                    (9, 5, 64),
                    (3, 7, 64),
                    (3, 7, 128),
                    (5, 6, 64),
                    (7, 5, 64),
                    (7, 6, 128),
                    (8, 7, 16),
                ],
            ),
        )
    ):
        tag = "casa" + str(house)
        badges(5)
        visit(k, *places[0])
        photo(tag + "-cinco")
        stats()
        clear()
        assert not g.var(vr)
        badges(6)
        visit(k, *places[0])
        photo(tag + "-seis")
        g.press(2, 2, 42)
        g.press(2, 2, 42)
        g.press(2)
        photo(tag + "-recusa")
        clear()
        assert not g.var(vr)
        visit(k, *places[0])
        clear()
        assert g.var(vr) == 0xC100
        initial = qty()
        assert initial == 5 * house
        visit(k, *places[0])
        photo(tag + "-vendedor-cedo")
        clear()
        assert g.var(vr) == 0xC100
        for i in range(7):
            if not house and i == 6:
                stuff()
            visit(k, *places[(i + 1) % 7])
            photo(tag + "-" + str(i + 1))
            stats()
            battle(tag + "-" + str(i + 1), i == 6)
            if not house and i == 6:
                assert g.var(vr) == 0xC17F and qty() == 0
                b = c.read32(SAVE1)
                c.write16(b + 0xF0C, 0)
                c.write16(b + 0xF0E, c.read16(c.read32(0x030052D0) + 0xB4))
                visit(k, *places[0])
                photo(tag + "-buscar")
                clear()
            assert g.var(vr) == (0xC100 + (1 << (i + 1)) - 1 if i != 6 else 0xC1FF)
            if i == 0:
                visit(k, *places[1])
                photo(tag + "-ja-venceu")
                clear()
                assert g.var(vr) == 0xC101
            if i == 1:
                g.save_continue(folder / (tag + ".sav"))
                assert g.var(vr) == 0xC103
        visit(k, *places[0])
        photo(tag + "-repetir")
        clear()
        assert qty() == initial + 5
        print("premio", tag, initial, qty(), flush=True)


if __name__ == "__main__":
    try:
        run()
    except:
        photo("failure")
        stats()
        raise
    finally:
        c.stop()
