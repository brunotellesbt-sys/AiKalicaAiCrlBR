"""Conferir as encostas, as barreiras e os saves anteriores no mGBA."""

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
    points = {
        "porto1": (46, 30, 2),
        "ilha1": (12, 21, 18),
        "praia": (46, 35, 43),
        "placa": (13, 9, 3),
        "oeste4": (15, 5, 6),
        "sul4": (15, 34, 38),
        "cais6-leste": (18, 15, 28),
        "cais6-oeste": (18, 2, 29),
        "water": (56, 17, 87),
    }
    data = {}

    def warp(n, x, y):
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x186, 1)
        g.warp((37, n), x, y)
        c.frames(80, 0)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)

    def cell(x, y):
        return (
            c.read16(c.read32(0x3002618) + 2 * ((y + 7) * c.read32(0x3002610) + x + 7))
            & 65535
        )

    def step(key, blocked=False):
        was = state()
        for _ in range(2):
            g.press(field["DIR"][key][0], 7, 44)
            if not g.unlocked():
                g.resume_walk()
            if was != state():
                break
        assert g.unlocked() and (state() == was) == blocked, (
            was,
            key,
            state(),
            blocked,
        )
        return state()

    for label, path in [("antes", old), ("depois", new)]:
        g = boot(path, seed)
        data[label] = sha256(path.read_bytes()).hexdigest()
        for key, spot in points.items():
            warp(*spot)
            photo(label + "-" + key)
            if key == "porto1" and label == "depois":
                assert cell(33, -1) == 0x1643
                seq = [step(d) for d in "UUUUDDDD"]
                assert seq[3] == (37, 12, 22, 18) and seq[-1] == (37, *spot)
                data["trajeto"] = seq
            if key == "ilha1":
                assert cell(25, 19) == 0x1643
        if label == "depois":
            for name, n, x, y, direction in [
                ("leste", 18, 15, 29, "D"),
                ("oeste", 18, 2, 29, "D"),
                ("penhasco", 15, 34, 38, "D"),
                ("fenda", 15, 1, 6, "U"),
                ("canal", 56, 18, 88, "D"),
                ("meio", 56, 21, 91, "U"),
            ]:
                warp(n, x, y)
                assert g.surfing()
                if name == "meio":
                    step("U")
                data[name] = step(direction, True)
            warp(15, 11, 39)
            assert step("D")[:2] == (92, 24)
            data["rota66"] = step("U")
            assert state() == (37, 15, 11, 39)
        c.stop()

    for tag, n, x, y, safe, wall, move in [
        ("porto", 46, 30, 2, (30, 2), None, "U"),
        ("oeste4", 15, 1, 5, (1, 6), "U", "D"),
        ("water", 56, 18, 91, (18, 88), "D", "U"),
    ]:
        oldsave = folder / (tag + "-antigo.sav")
        g = boot(old, seed)
        warp(n, x, y)
        assert g.surfing()
        a = g.save_continue(oldsave)
        c.stop()
        g = boot(new, oldsave)
        c.frames(80, 0)
        assert state() == (37, n, *safe) and g.surfing() and g.unlocked(), (
            tag,
            state(),
            safe,
        )
        if wall:
            step(wall, True)
        if tag == "porto":
            assert cell(33, -1) == 0x1643
        there = step(move)
        back = step({"U": "D", "D": "U"}[move])
        assert back == (37, n, *safe)
        b = g.save_continue(folder / (tag + "-novo.sav"))
        assert g.surfing() and state() == back
        data[tag + "-continue"] = dict(
            origem=[37, n, x, y], ida=there, volta=back, antes=a, depois=b
        )
        c.stop()
        print(ed, tag, there, back, flush=True)
    (folder / "campo.json").write_text(json.dumps(data, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json", ".sav") and f != seed and f.name != "loaded.sav":
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
