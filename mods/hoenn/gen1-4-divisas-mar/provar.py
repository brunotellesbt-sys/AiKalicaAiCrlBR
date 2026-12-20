"""Conferir a fileira de pedras nas duas vistas e a borda da Ilha 5 no mGBA."""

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

    island = (37, 52, 0, 35)
    lane = (91, 99, 3, 1)
    wall = "#####......####"
    g = boot(old, seed)
    warp(island)
    result["ilha-antes"] = stones("ilha-antes", 80)
    assert result["ilha-antes"][6] == "."
    warp(lane)
    result["canal-antes"] = stones("canal-antes", 64)
    assert result["canal-antes"] == "....#......#...", result
    oldsave = folder / "antes.sav"
    result["save-antes"] = g.save_continue(oldsave)
    c.stop()
    g = boot(new, oldsave)
    c.frames(80, 0)
    assert state() == lane and g.surfing()
    c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)
    result["canal"] = stones("canal", 64)
    assert result["canal"] == wall, result
    path = []
    for direction, target in zip(
        "UUUDDD",
        [
            (91, 99, 3, 0),
            (91, 64, 16, 28),
            (91, 64, 16, 27),
            (91, 64, 16, 28),
            (91, 99, 3, 0),
            lane,
        ],
    ):
        path.append(step(direction, target))
        assert g.surfing()
        if len(path) == 3:
            result["norte"] = stones("norte", 112)
            assert result["norte"] == wall, result
    result["volta"] = stones("volta", 64)
    assert result["volta"] == wall, result
    result["percurso"] = path
    print(ed, path, flush=True)
    warp(island)
    result["ilha"] = stones("ilha", 80)
    assert result["ilha"][6] == "#", result
    step("L", island)
    step("R", (37, 52, 1, 35))
    step("L", island)
    result["save-depois"] = g.save_continue(folder / "depois.sav")
    c.frames(80, 0)
    assert state() == island and g.surfing() and g.unlocked()
    result["retomada"] = stones("retomada", 80)
    assert result["retomada"][6] == "#"
    step("L", island)
    step("U", (37, 52, 0, 34))
    step("D", island)
    c.stop()
    print(ed, "Ilha 5 OK", flush=True)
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
