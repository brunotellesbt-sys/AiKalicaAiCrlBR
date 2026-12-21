"""Antes e depois em Two Island. O posicionamento inicial prepara apenas os saves antigos."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [
    str(ROOT / "Aqui/ia5-camaras-e-treino/sem-bases"),
    str(ROOT / "Aqui/ia5-camaras-e-treino/habitats-234"),
    str(ROOT / "tools/hoenn"),
]
from divisas_248 import KEYS, Trip
from prova import FIELD, Run, bridge, fast, game
from validate_atlas_approved_routes import capture_atlas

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

ISLAND = 0x250D


def atlas(g, shot):
    c = g.c
    capture_atlas(
        {
            "lib": c,
            "s": SYM,
            "press": lambda k: g.press(k, 2, 40),
            "step": lambda n: c.frames(n, 0),
            "picture": shot,
        }
    )
    ptr = c.read32(SYM["sJourneyWorldMap"])
    assert [c.read8(ptr + j) for j in (2060, 2061)] == [167, 40]
    for key, steps, point, name in [
        (32, 9, (140, 40), None),
        (64, 4, (140, 28), "mt-ember"),
        (32, 3, (131, 28), "kindle"),
        (32, 22, (65, 28), None),
        (128, 6, (65, 46), "rota-97"),
        (32, 3, (56, 46), "curva"),
    ]:
        for _ in range(steps):
            g.press(key, 2, 20)
        assert (c.read8(ptr + 2056), c.read8(ptr + 2057)) == point
        if name:
            shot(name)
    g.press(2, 2, 200)
    g.press(2, 2, 90)
    assert not c.read32(SYM["sJourneyWorldMap"])


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def play(c, cart, battery, folder, prefix, row, phase, xy, mode, save, tag):
    with TemporaryDirectory() as tmp:
        g = Run(c, cart, battery, Path(tmp), FIELD)
        t = Trip(g, folder)

        def verify(x, y, m):
            assert t.state() == (ISLAND, x, y, m) and g.unlocked(), (
                prefix,
                t.state(),
                x,
                y,
                m,
            )

        def shot(key):
            label = prefix + "-" + key
            t.shot(label)
            row["telas"][key] = [t.state(), t.frames[label]]

        def resume(file):
            pos = t.state()
            t.svc.save_and_continue(file)
            c.frames(100, 0)
            verify(*pos[1:])
            row["baterias"][file.name] = [pos, digest(file)]

        def move(seq, final=8):
            for j, button in enumerate(seq):
                t.move(button)
                m = final if j == len(seq) - 1 else 8
                verify(*t.state()[1:3], m)
                row["passos"].append([button, *t.state()])

        def surf(direction, x, y):
            pos = t.state()
            g.press(KEYS[direction][0], 16, 55)
            verify(*pos[1:])
            g.press(1, 2, 90)
            assert not g.unlocked()
            shot("pergunta-" + direction)
            for _ in range(15):
                if g.unlocked():
                    break
                g.press(1, 2, 80)
            c.frames(140, 0)
            for _ in range(12):
                if g.unlocked():
                    break
                g.press(2, 2, 45)
            verify(x, y, 8)
            row["passos"].append([direction + "+A", *t.state()])
            shot("surf-" + direction)

        try:
            if phase == "antes":
                fast(c)
                g.warp((37, 13), *xy)
                t.repel(500)
                c.frames(160, 0)
                verify(*xy, mode)
                resume(save)
                for _ in range(3):
                    g.press(KEYS["U" if mode == 8 else "L"][0], 8, 56)
                    verify(*xy, mode)
                if mode == 1:
                    g.press(1, 2, 100)
                    verify(*xy, mode)
                shot("bloqueio")
                if mode == 8:
                    atlas(g, shot)
                    verify(*xy, mode)
                return
            c.frames(140, 0)
            for _ in range(12):
                if g.unlocked():
                    break
                g.press(2, 2, 45)
            verify(*xy, mode)
            shot("continue")
            grid = c.read32(0x03002618)
            stride = c.read32(0x03002610)
            cells = run_path(str(HERE / "montar.py"))["CELLS"]
            row["agua"] = [
                c.read16(grid + 2 * ((y + 7) * stride + x + 7)) & 65535
                for x, y, _, b in cells
            ]
            assert row["agua"] == [b for x, y, _, b in cells], row["agua"]
            if mode == 8:
                atlas(g, shot)
                verify(*xy, mode)
                move("UU")
                move("R", 1)
                verify(15, 13, 1)
                shot("desembarque")
                resume(folder / "a-pe.sav")
                surf("L", 14, 13)
                move("UUUUUULLRRDDDDDDD")
                move("R")
                move("U", 1)
                verify(15, 13, 1)
                surf("D", 15, 14)
                move("LD")
            else:
                surf("L", 14, 13)
                move("R", 1)
            verify(*xy, mode)
            resume(folder / f"{tag}-novo.sav")
            shot("retorno")
        finally:
            c.stop()


def run(lib, base, new, folder, ed):
    folder = folder / ed
    folder.mkdir(parents=True)
    name, seed = game(ed)
    c = bridge(lib)
    before, after = base / name.name, new / name.name
    record = {
        "antes": digest(before),
        "depois": digest(after),
        "semente": digest(seed),
        "casos": {},
    }
    for tag, xy, mode in [("agua", (14, 15), 8), ("grama", (15, 13), 1)]:
        save = folder / f"{tag}-antigo.sav"
        for phase, cart, battery in [("antes", before, seed), ("depois", after, save)]:
            prefix = f"{tag}-{phase}"
            row = record["casos"][prefix] = {"passos": [], "telas": {}, "baterias": {}}
            print(ed, prefix, flush=True)
            play(c, cart, battery, folder, prefix, row, phase, xy, mode, save, tag)
    (folder / "campo.json").write_text(json.dumps(record, indent=1) + "\n")


def replay(lib, carts, folder, ed):
    """Repetir apenas o Continue com os dois saves originais da Ilha 2."""
    folder = folder / ed
    folder.mkdir(parents=True)
    old = HERE / "provas" / ed
    cart = carts / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    c = bridge(lib)
    record = {"rom": digest(cart), "origem": {}, "casos": {}}
    for tag, xy, mode in [("agua", (14, 15), 8), ("grama", (15, 13), 1)]:
        battery = old / f"{tag}-antigo.sav"
        record["origem"][battery.name] = digest(battery)
        prefix = f"{tag}-depois"
        row = record["casos"][prefix] = {"passos": [], "telas": {}, "baterias": {}}
        play(c, cart, battery, folder, prefix, row, "depois", xy, mode, None, tag)
        assert digest(battery) == record["origem"][battery.name]
    (folder / "campo.json").write_text(json.dumps(record, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "--replay":
        replay(*(Path(a).resolve() for a in sys.argv[2:5]), sys.argv[5])
    else:
        run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
