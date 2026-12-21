"""Circuit Town no mGBA. Usar baterias descartáveis e os botões da campanha."""

from collections import deque
import ctypes
from hashlib import sha256
import json, os, sys
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "gen1-4-fire-emerald"))
sys.path.insert(0, str(ROOT / "tools/hoenn"))
SYM = {
    "gMain": 0x030067D4,
    "sNumStartMenuActions": 0x0203AEAE,
    "sCurrentStartMenuActions": 0x0203AEA0,
    "sStartMenuItems": 0x09091950,
    "StartMenuWorldMapCallback": 0x0821E0E8,
    "sStartMenuCursorPos": 0x0203AE9C,
    "CB2_JourneyWorldMap": 0x0817AAC4,
    "sJourneyWorldMap": 0x02009A78,
}


from validate_atlas_approved_routes import capture_atlas

FireRun = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))["FireRun"]
CounterTest = run_path(str(HERE.parent / "gen1-4-dewford-training/test_counter.py"))[
    "CounterTest"
]
module = run_path(str(HERE / "montar.py"))
PEOPLE = module["PEOPLE"]
PLAZA, STREET = (37, 44), (96, 98)
NURSE, MART = (96, 99), (96, 101)


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = (out / ed).resolve()
    folder.mkdir(exist_ok=True, parents=True)
    seed = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion" / ed / "areia-antes.sav"
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    log = dict(
        edicao=ed,
        rom_sha256=sha256((updated / name).read_bytes()).hexdigest(),
        base=sha256((base / name).read_bytes()).hexdigest(),
    )
    files = []

    def state():
        return (g.location(), g.position(), g.unlocked())

    def check(k, xy):
        assert state() == (k, xy, True), (state(), k, xy)

    def photo(tag):
        print(tag, state(), flush=True)
        log[tag] = state()
        dest = folder / (tag + ".png")
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(dest)
        files.append(dest)

    def place(k, x, y):
        g.warp(k, x, y)
        c.frames(160, 0)
        check(k, (x, y))

    def atlas(tag):
        start = state()

        def picture(name):
            p = c.read32(SYM["sJourneyWorldMap"])
            values = [
                c.read16(p + 2052),
                c.read16(p + 2054),
                *(c.read8(p + i) for i in (2056, 2057, 2060, 2061, 2062)),
            ]
            assert values == [1224, 1224, 83, 6, 83, 6, int(name == "atlas-2x")], (
                tag,
                values,
            )
            photo(tag + "-" + name)
            log[tag + "-" + name] = values

        capture_atlas(
            dict(
                lib=c,
                s=SYM,
                press=lambda k: g.press(k, 2, 40),
                step=lambda n: c.frames(n, 0),
                picture=picture,
            )
        )
        g.press(2, 2, 200)
        g.press(2, 2, 90)
        assert state() == start

    def save(tag):
        start = state()
        sym = SYM
        g.press(8, 2, 110)
        count = c.read8(sym["sNumStartMenuActions"])
        actions = [c.read8(sym["sCurrentStartMenuActions"] + i) for i in range(count)]
        (index,) = [
            i
            for i, action in enumerate(actions)
            if c.read32(sym["sStartMenuItems"] + action * 8 + 4) & ~1 == 0x0821DF28
        ]
        for _ in range(count):
            if c.read8(sym["sStartMenuCursorPos"]) == index:
                break
            g.press(128, 2, 20)
        assert c.read8(sym["sStartMenuCursorPos"]) == index
        g.press(1, 2, 120)
        photo(tag + "-save")
        g.press(1, 2, 150)
        g.press(1, 2, 700)
        battery = folder / f"{tag}.sav"
        assert c.export_save(os.fsencode(battery))
        c.stop()
        g.boot(battery)
        assert state() == start, (start, state())
        photo(tag + "-continue")
        files.append(battery)
        log[tag + "-bateria"] = sha256(battery.read_bytes()).hexdigest()
        return battery

    def enter(key, k, x, y):
        g.press(key, 12, 220)
        check(k, (x, y))

    def street(x, tag, interior, xy):
        dx = x - g.position()[0]
        if dx:
            g.walk("right" if dx > 0 else "left", abs(dx))
        check(STREET, (x, 11))
        photo(tag + "-fora")
        enter(64, interior, *xy)
        photo(tag + "-dentro")
        enter(128, STREET, x, 11)

    def cross():
        g.walk("up", 6)
        check(PLAZA, (56, 0))
        photo("subida")
        g.walk("up", 1)
        check(STREET, (20, 17))
        photo("divisa")
        g.walk("up", 6)
        check(STREET, (20, 11))
        photo("rua")

    game = module["Campaign"]((updated / name).read_bytes())

    def walk_to(goal):
        # Planejar só em células de chão desocupadas e conferir cada passo
        # no jogo. Escadas e portas são testadas separadamente.
        k = g.location()
        a = module["grid"](game, k)
        blocked = {(x, y) for _, x, y, _ in PEOPLE[k[1] - 102]}
        queue = deque([(g.position(), [])])
        seen = {g.position()}
        while queue:
            (x, y), path = queue.popleft()
            if (x, y) == goal:
                for key, xy in path:
                    g.walk(key, 1)
                    check(k, xy)
                return
            for key, u, v in (
                ("left", x - 1, y),
                ("right", x + 1, y),
                ("up", x, y - 1),
                ("down", x, y + 1),
            ):
                if not (0 <= u < len(a[0]) and 2 <= v < len(a)):
                    continue
                if (u, v) in blocked or (u, v) in seen or a[v][u] & 0xC00:
                    continue
                seen.add((u, v))
                queue.append(((u, v), path + [(key, (u, v))]))
        raise AssertionError((k, goal))

    def talk():
        i = g.location()[1] - 102
        for j, (_, x, y, _) in enumerate(PEOPLE[i]):
            walk_to((x, y + 1))
            g.press(64, 2, 16)
            assert g.position() == (x, y + 1) and j + 1 in g.visible()
            photo(f"sala{i + 1}-{j + 1}")
            g.press(1, 2, 125)
            assert not g.unlocked()
            photo(f"vizinho{i + 1}-{j + 1}")
            g.resume_walk()

    def floors(first, tag):
        door = 5 if first == 102 else 29
        place(STREET, door, 11)
        enter(64, (96, first), 3, 8)
        talk()
        walk_to((3, 2))
        enter(64, (96, first + 1), 3, 2)
        photo(tag + "-2")
        talk()
        walk_to((1, 2))
        enter(64, (96, first + 2), 1, 2)
        photo(tag + "-3")
        talk()
        walk_to((1, 2))
        save(tag)
        enter(64, (96, first + 1), 1, 2)
        g.walk("right", 2)
        enter(64, (96, first), 3, 2)
        photo(tag + "-1")
        if tag == "leste":
            atlas("predio")
        walk_to((3, 8))
        enter(128, STREET, door, 11)
        photo(tag + "-volta")

    def services():
        place(NURSE, 2, 6)
        enter(32, (96, 100), 2, 6)
        photo("centro-2")
        enter(32, NURSE, 2, 6)
        place(NURSE, 7, 4)
        hp = 0x20365CC + 0x56
        c.write16(hp, 1)
        g.press(64, 2, 16)
        for i in range(16):
            g.press(1, 2, 135)
            if i in (1, 4, 5):
                photo("cura" + str(i))
            if g.unlocked():
                break
        check(NURSE, (7, 4))
        assert c.read16(hp) == c.read16(hp + 2) > 1
        log["hp"] = [1, c.read16(hp), c.read16(hp + 2)]
        place(MART, 4, 3)
        g.press(32, 2, 16)
        counter = CounterTest(g)
        before = counter.balance()
        balls = counter.slots(1)
        for i in range(8):
            g.press(1, 2, 110)
            if i in (2, 3, 5, 7):
                photo("compra" + str(i))
        after = counter.balance()
        assert after == before - 200, (before, after)
        log["saldo"] = [before, after]
        changes = [(v, w) for v, w in zip(balls, counter.slots(1)) if v != w]
        assert changes == [((1, 4), (1, 5))], changes
        log["bolas"] = changes
        g.resume_walk()
        # Disparar o callback nativo de derrota, sem simular uma batalha.
        c.write16(hp, 0)
        c.write32(0x030067D8, 0x081A7CCD)
        for i in range(15):
            c.frames(160, 0)
            if i == 4:
                photo("retorno")
            if i > 4 and g.unlocked():
                break
            g.press(1, 2, 8)
        check(NURSE, (7, 4))
        assert c.read16(hp) == c.read16(hp + 2) > 1
        photo("recuperado")

    g = FireRun(c, (base / name).resolve(), seed, folder, 0x081A7A31)
    try:
        place(PLAZA, 56, 6)
        old = save("anterior")
        photo("entrada-antes")
    finally:
        c.stop()
    g = FireRun(c, (updated / name).resolve(), old, folder, 0x081A7A31)
    try:
        check(PLAZA, (56, 6))
        photo("entrada-depois")
        cross()
        atlas("rua")
        save("rua")
        street(14, "centro", NURSE, (7, 8))
        p = c.read32(0x030052CC)
        assert bytes(c.read8(p + 28 + i) for i in range(8)) == bytes(
            [96, 98, 255, 0, 14, 0, 11, 0]
        )
        street(5, "oeste", (96, 102), (3, 8))
        street(23, "mart", MART, (4, 7))
        street(29, "leste", (96, 105), (3, 8))
        g.walk("left", 8)
        g.walk("down", 13)
        check(PLAZA, (57, 6))
        photo("volta")
        services()
        atlas("centro")
        floors(102, "oeste")
        floors(105, "leste")
    finally:
        c.stop()
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.name)
        z.writestr("resultado.json", json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
