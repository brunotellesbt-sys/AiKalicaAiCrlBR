"""Percorrer beirais, toldo e copas e retomar baterias no mGBA."""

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


class RoofRun(field["Regional"]):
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
        g = RoofRun(c, rom, battery, folder, field["FIELD"])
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
    build = run_path(str(HERE / "montar.py"))
    rows = build["ROWS"]

    def step(letter):
        key, dx, dy = field["DIR"][letter]
        a, b, x, y = state()
        dest = (a, b, x + dx, y + dy)
        # Nas duas copas junto à divisa, entrar e sair pelo lado de Fallarbor.
        if dest == (0, 13, -1, y):
            dest = (0, 29, 39, y)
        elif dest == (0, 29, 40, y):
            dest = (0, 13, 0, y)
        for _ in range(2):
            g.press(key, 7, 58)
            if not g.unlocked():
                g.resume_walk()
            if state() != (a, b, x, y):
                break
        if state() != dest or not g.unlocked():
            photo("stop")
        assert state() == dest and g.unlocked(), (
            letter,
            (a, b, x, y),
            state(),
            g.surfing(),
        )

    def warp(k, x, y):
        # Preparo isolado. Na Ilha 4, marcar a chegada para evitar a cena inicial.
        if k == (37, 15):
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x186, 1)
        g.warp(k, x, y)
        c.frames(90, 0)
        assert state() == (*k, x, y) and g.unlocked()

    def test_path(i, k, x, y, w):
        right = x + w - 1
        if k == build["R114"] and y in (21, 23):
            return (*build["FALLARBOR"], 0, y), "L" * w + "R" * w
        if i == 18:
            return (*k, x + 1, y - 1), "DL" + "R" * (w - 1) + "L" * (w - 2) + "U"
        if (
            i in (10, 25)
            or k == build["FALLARBOR"]
            and y == 26
            or k == (0, 28)
            or k == build["R114"]
            and y in (17, 19, 20)
        ):
            return (*k, x, y - 1), "D" + "R" * (w - 1) + "L" * (w - 1) + "U"
        if i in (6, 9, 11, 12, 17, 20) or k == build["PALLET"] and x == 0:
            return (*k, right + 1, y), "L" * w + "R" * w
        return (*k, x - 1, y), "R" * w + "L" * w

    report = []
    for i, (k, x, y, w, level) in enumerate(rows):
        print(i, k, x, y, flush=True)
        left, right = x, x + w - 1
        start, path = test_path(i, k, x, y, w)
        tag = f"{i:02d}"
        g = boot(old, seed)
        warp(start[:2], *start[2:])
        photo(tag + "-base")
        for _ in range(2):
            g.press(field["DIR"][path[0]][0], 7, 48)
        assert state() == start and g.unlocked() and g.surfing() == (level == 1), (
            i,
            state(),
        )
        battery = folder / (tag + "-base.sav")
        result[battery.name] = g.save_continue(battery)
        c.stop()
        g = boot(new, battery)
        c.frames(80, 0)
        assert state() == start and g.unlocked(), (i, state())
        photo(tag + "-antes")
        assert g.surfing() == (level == 1), (state(), g.surfing())
        visited = set()
        for n, letter in enumerate(path):
            step(letter)
            if n == len(path) - 1:
                assert state() == start
                break
            xx, yy = g.position()
            assert g.location() == k and yy == y and g.surfing() == (level == 1), (
                state(),
                g.surfing(),
            )
            if xx == x + w // 2 and xx not in visited:
                photo(tag + "-meio")
                saved = folder / (tag + "-meio.sav")
                result[saved.name] = g.save_continue(saved)
                c.frames(80, 0)
                assert (
                    state() == (*k, xx, y)
                    and g.surfing() == (level == 1)
                    and g.unlocked()
                ), (i, state())
                photo(tag + "-retomada")
                for _ in range(2):
                    g.press(128, 7, 40)
                assert state() == (*k, xx, y) and g.unlocked(), state()
            if xx in (left, right) and xx not in visited:
                photo(tag + f"-{xx}")
            visited.add(xx)
        assert visited == set(range(x, x + w))
        report.append([*k, x, y, w, level, start, path])
        c.stop()
    result["casos"] = report
    # Usar a bateria da base no jogo novo. A janela salva traz colisões antigas.
    for tag, k, x, y, path, wet in (
        ("ginasio", build["CINNABAR"], 16, 1, "RRR", False),
        ("copa", build["PALLET"], 21, 28, "D", False),
        ("porto", build["PALLET"], 22, 18, "LLL", True),
    ):
        print("Continue", tag, flush=True)
        g = boot(old, seed)
        warp(k, x, y)
        photo(tag + "-antes")
        key = field["DIR"][path[0]][0]
        for _ in range(2):
            g.press(key, 7, 48)
        assert state() == (*k, x, y)
        battery = folder / (tag + "-antes.sav")
        result[battery.name] = g.save_continue(battery)
        c.stop()
        g = boot(new, battery)
        c.frames(80, 0)
        assert state() == (*k, x, y) and g.surfing() == wet
        photo(tag + "-depois")
        for letter in path:
            step(letter)
        position = state()
        saved = folder / (tag + "-depois.sav")
        result[saved.name] = g.save_continue(saved)
        c.frames(80, 0)
        assert state() == position and g.surfing() == wet and g.unlocked()
        photo(tag + "-retomada")
        for letter in reversed(path):
            step(field["BACK"][letter])
        assert state() == (*k, x, y)
        c.stop()
    (folder / "teste.json").write_text(json.dumps(result, indent=2) + "\n")

    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if (
                f.suffix in (".png", ".json", ".sav")
                and f != seed
                and f.name not in ("loaded.sav", "stop.png")
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
