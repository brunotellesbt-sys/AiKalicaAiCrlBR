"""Conferir o contorno, os barcos e a ponte no mGBA."""

import ctypes, sys, json
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "gen1-4-fire-emerald"))
field = run_path(str(ROOT / "Aqui/ia6-kanto/margens/campo.py"))
title = run_path(str(HERE.parent / "gen1-4-fire-emerald/provar.py"))


class SeaRun(field["Regional"]):
    boot = title["FireRun"].boot


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    def boot(rom, battery):
        g = SeaRun(c, rom, battery, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def state():
        return (*g.location(), *g.position())

    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    result = {
        key: sha256(path.read_bytes()).hexdigest()
        for key, path in (("antes", old), ("depois", new))
    }

    def step(direction, expected):
        origin = state()
        for _ in range(2):
            g.press(field["DIR"][direction][0], 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if state() != origin:
                break
        assert state() == expected and g.unlocked(), (
            origin,
            direction,
            state(),
            expected,
        )
        return state()

    def warp(pos):
        g.warp(pos[:2], *pos[2:])
        c.frames(80, 0)
        assert state() == pos and g.unlocked() and g.surfing()

    def stones(tag, row):
        photo(tag)
        # Separar o cinza das pedras dos quadros animados da água.
        with Image.open(folder / (tag + ".png")) as im:
            scores = [
                sum(
                    max(p) - min(p) < 60 and min(p) > 140
                    for p in (
                        im.getpixel((i, j))
                        for i in range(16 * x, 16 * x + 16)
                        for j in range(row - 8, row + 8)
                    )
                )
                for x in range(15)
            ]
        return "".join("#" if n >= 24 else "." for n in scores)

    def bridge(tag):
        g.warp((37, 5), 32, 30)
        c.frames(80, 0)
        assert state() == (37, 5, 32, 30) and g.unlocked() and not g.surfing()
        photo(tag)

    def boat(tag):
        photo(tag)
        with Image.open(folder / (tag + ".png")) as img:
            # O casco do catamarã tem uma faixa vermelha contínua.
            count = sum(
                r > 140 and r > g + 55 and r > b + 30
                for x in range(240)
                for y in range(30, 47)
                for r, g, b in [img.getpixel((x, y))]
            )
        result[tag] = count
        print(ed, tag, count, flush=True)
        return count

    def repel():
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    g = boot(old, seed)
    bridge("ponte-antes")
    warp((92, 90, 6, 7))
    photo("bloco-antes")
    warp((93, 0, 19, 0))
    assert boat("sul-antes") == 0
    battery = folder / "antes.sav"
    result["save-antes"] = g.save_continue(battery)
    c.stop()
    g = boot(new, battery)
    c.frames(80, 0)
    print("Continue", state(), g.surfing(), g.unlocked(), flush=True)
    assert boat("sul-continue") > 150
    assert state() == (93, 0, 19, 1) and g.surfing() and g.unlocked()
    repel()
    step("U", (93, 0, 19, 1))
    bridge("ponte")
    step("U", (37, 5, 32, 29))
    step("D", (37, 5, 32, 30))
    warp((37, 50, 29, 19))
    result["resort"] = stones("resort", 96)
    assert result["resort"] == ".." + "#" * 13
    step("D", (37, 50, 29, 19))
    warp((37, 51, 2, 8))
    photo("labirinto")
    warp((95, 80, 16, 7))
    repel()
    step("D", (93, 0, 8, 0))
    step("U", (95, 80, 16, 7))
    photo("oeste")
    warp((37, 16, 0, 19))
    repel()
    step("D", (37, 16, 0, 19))
    photo("ilha")
    path = []

    def walk(direction, expected):
        path.append(step(direction, expected))
        assert g.surfing()

    west = [(92, 90, 7, 7), (92, 90, 6, 7)]
    south = [(93, 0, 17, 0), (93, 0, 17, 1)]
    east = (
        [(93, 0, x, 1) for x in range(18, 24)]
        + [(93, 1, x, 1) for x in range(3)]
        + [(92, 52, x, 57) for x in range(4)]
    )
    for point in west:
        walk("L", point)
    photo("costa")
    for point in south:
        walk("D", point)
    for i, point in enumerate(east):
        walk("R", point)
        if i == 10:
            c.frames(160, 0)
        if i in (1, 5, 7, 10):
            assert boat(f"leste-{i}") > 30
    result["linha"] = stones("linha", 64)
    assert result["linha"] == "#" * 15
    step("U", east[-1])
    walk("D", (93, 4, 6, 0))
    walk("U", east[-1])
    for point in reversed([south[-1]] + east[:-1]):
        walk("L", point)
    for point in [south[0], west[-1]]:
        walk("U", point)
    photo("costa-volta")
    walk("R", west[0])
    walk("R", (37, 16, 0, 19))
    photo("ilha-volta")
    result["percurso"] = list(path)
    walk("L", west[0])
    result["save-depois"] = g.save_continue(folder / "depois.sav")
    c.frames(80, 0)
    assert state() == west[0] and g.surfing() and g.unlocked()
    photo("retomada")
    step("R", (37, 16, 0, 19))
    c.stop()
    print(ed, "Ilha 5 e Vermilion OK", flush=True)
    (folder / "campo.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if (
                f.suffix in (".png", ".json", ".sav")
                and f != seed
                and f.name != "loaded.sav"
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
