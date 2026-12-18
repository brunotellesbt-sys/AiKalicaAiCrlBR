import ctypes, sys
from pathlib import Path
from zipfile import ZipFile
from runpy import run_path
import json

root = Path.cwd()
margens = run_path(str(root / "Aqui/ia6-kanto/margens/campo.py"))
Regional, FIELD = margens["Regional"], margens["FIELD"]
c = ctypes.CDLL(sys.argv[1])
c.image.restype = ctypes.c_void_p
c.read32.restype = ctypes.c_uint32
folder = Path(sys.argv[2]).resolve()
edition = sys.argv[3]
folder.mkdir(exist_ok=True, parents=True)
name = f"Pokemon-Journey-Gen1-4-{edition}.gba"
old, new = [Path(a).resolve() / name for a in sys.argv[4:6]]
seed = folder / "inicio.sav"
with ZipFile(f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip") as z:
    seed.write_bytes(z.read("A/lilycove.sav"))


def boot(rom, save):
    g = Regional(c, rom, save, folder, FIELD)
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()
    return g


def check(g, room, pt, sea):
    assert g.unlocked() and (g.location(), g.position(), g.surfing()) == (room, pt, sea), (
        g.unlocked(),
        g.location(),
        g.position(),
        g.surfing(),
        room,
        pt,
        sea,
    )


def step(g, d, wait=50):
    for i in range(2):
        prev = g.location(), g.position()
        g.press(d, 7, wait)
        if prev != (g.location(), g.position()):
            break


HERE = Path(__file__).resolve().parent
DIR = {16: (1, 0, 32), 32: (-1, 0, 16), 64: (0, -1, 128), 128: (0, 1, 64)}


def move(g, d):
    for i in range(3):
        before = g.location(), g.position()
        g.press(d, 7, 40)
        if not g.unlocked():
            g.resume_walk()
        if before != (g.location(), g.position()):
            return
    raise AssertionError(("passagem", before, d))


def cross(g, room, pt, d, n):
    dx, dy, back = DIR[d]

    def at(i):
        check(g, room, (pt[0] + dx * i, pt[1] + dy * i), i == 0)

    at(0)
    for i in range(1, n + 1):
        move(g, d)
        at(i)
    for i in range(n - 1, 0, -1):
        move(g, back)
        at(i)
    g.press(back, 4, 30)
    for _ in range(10):
        g.press(1, 2, 64)
        if g.surfing() and g.unlocked():
            break
    c.frames(90, 0)
    at(0)


def beaches(selected):
    results = {}
    for k, options in json.loads((HERE / "percursos.json").read_bytes()).items():
        if selected and k not in selected:
            continue
        room = tuple(map(int, k.split(".")))
        for x, y, d, n in options:
            g = boot(new, seed)
            try:
                g.warp(room, x, y)
                c.frames(150, 0)
                start = (x, y)
                check(g, room, start, True)
                if k in ("90.3", "90.39", "92.52", "92.53", "93.9", "93.14", "93.19"):
                    g.photo(k)
                cross(g, room, start, d, n)
                digest = g.save_continue(folder / (k + ".sav"))
                check(g, room, start, True)
                results[k] = dict(inicio=start, direcao=d, passos=n, save=digest)
                print("OK", k, x, y, flush=True)
                break
            except (AssertionError, RuntimeError, StopIteration) as err:
                print("tentativa", k, x, y, repr(err), flush=True)
            finally:
                c.stop()
        else:
            print("REVER", k, flush=True)
        (folder / "praias.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


def tile(x, y):
    w = c.read32(0x03002610)
    ptr = c.read32(0x03002618)
    return c.read16(ptr + 2 * (w * (y + 7) + x + 7))


def extras():
    results = {}
    for tag, pos in [
        ("porto", (64, 10)),
        ("casco", (66, 13)),
        ("hoenn", (11, 12)),
        ("caverna", (10, 26)),
    ]:
        room = {"hoenn": (92, 53), "caverna": (90, 39)}.get(tag, (37, 44))
        g = boot(old, seed)
        g.warp(room, *pos)
        c.frames(160, 0)
        g.photo(tag + "-antes")
        out = folder / (tag + "-antigo.sav")
        previous = g.save_continue(out)
        c.stop()
        g = boot(new, out)
        c.frames(160, 0)
        start = (65, 13) if tag == "casco" else pos
        check(g, room, start, False)
        g.photo(tag)
        if room == (37, 44):
            assert g.actors()["14"] == [68, 13]
            assert [tile(x, 10) for x in range(65, 68)] == [0x3307, 0x3307, 0x3308]
            assert tile(66, 13) == 0x152B
        if tag == "porto":
            for i in [65, 66, 67, 66, 65, 64]:
                move(g, 16 if i > g.position()[0] else 32)
                check(g, room, (i, 10), False)
            step(g, 64, 195)
            check(g, (76, 48), (11, 14), False)
            assert g.actors()["2"] == [16, 12]
            g.photo("interior")
            results["interior"] = g.save_continue(folder / "interior.sav")
            step(g, 128, 195)
        else:
            if tag == "caverna":
                assert tile(*pos) == 0x33CA
            if tag == "hoenn":
                assert tile(10, 11) == 0x3398
            for key in ([32, 16] if tag in ("casco", "hoenn") else [16, 32]):
                move(g, key)
        check(g, room, start, False)
        current = g.save_continue(folder / (tag + ".sav"))
        check(g, room, start, False)
        results[tag] = dict(antes=previous, depois=current, posicao=start)
        print(tag, start, flush=True)
        c.stop()
    (folder / "retomada.json").write_text(json.dumps(results, indent=2) + "\n")


def seams():
    points = [
        ((95, 40), (0, 6), 16, (90, 42), (0, 20), (6, 20), 0x33CA),
        ((91, 78), (27, 17), 16, (91, 86), (0, 12), (6, 20), 0x33CA),
        ((92, 83), (0, 6), 32, (92, 76), (32, 20), (28, 20), 0x33CB),
        ((92, 98), (0, 0), 32, (92, 76), (32, 22), (26, 22), 0x33CB),
        ((93, 37), (27, 17), 16, (93, 33), (0, 20), (6, 20), 0x33CA),
    ]
    results = {}
    for room, start, key, other, end, (x, y), expected in points:
        tag = "%d.%d" % room
        g = boot(old, seed)
        g.warp(room, *start)
        c.frames(80, 0)
        before = g.save_continue(folder / (tag + "-vizinho.sav"))
        c.stop()
        g = boot(new, folder / (tag + "-vizinho.sav"))
        check(g, room, start, True)
        dx, dy, back = DIR[key]
        i, j = start[0] + dx + x - end[0], start[1] + dy + y - end[1]

        def check_edge():
            assert tile(i, j) == expected, (tag, i, j, hex(tile(i, j)), hex(expected))

        check_edge()
        move(g, key)
        check(g, other, end, True)
        assert tile(x, y) == expected
        current = g.save_continue(folder / (tag + "-ilha.sav"))
        check(g, other, end, True)
        assert tile(x, y) == expected
        move(g, back)
        check(g, room, start, True)
        check_edge()
        results[tag] = dict(
            ilha=other, entrada=end, volta=start, origem=before, save=current, grade=[i, j, expected]
        )
        print(tag, other, hex(expected), flush=True)
        c.stop()
    (folder / "divisas.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    mode = sys.argv[6]
    if mode == "praias":
        beaches(sys.argv[7:])
    elif mode == "divisas":
        seams()
    elif mode == "porto":
        extras()
    else:
        raise ValueError(mode)
