"""Provas nativas da IA 2 para os casos 03, 05, 12 e Water Path."""

import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ALERT = HERE.parents[1] / "alerta-visual-234"
sys.path.insert(0, str(ALERT / "ia1/v13"))
from agua import walk as reproduce
from capturar import BASE, FIELD, UP, DOWN, LEFT, RIGHT, Regional, digest

PAL, ROUTE, ISLAND = (37, 0), (0, 30), (37, 56)


def state(g):
    return g.location(), g.position(), g.surfing()


def check(g, room, x, y, surf):
    assert state(g) == (room, (x, y), surf) and g.unlocked(), (
        state(g),
        room,
        x,
        y,
        surf,
    )


def photo(g, name):
    row = g.photo(name)
    row.update(sha256=digest(g.output / row["arquivo"]), surf=g.surfing())
    g.meta["imagens"].append(row)


def start(g, room, x, y, surf):
    g.warp(room, x, y)
    g.c.frames(140, 0)
    check(g, room, x, y, surf)
    g.meta["preparacoes"].append([len(g.inputs), room, x, y, surf])


def move(g, key, x, y, room=None, surf=None):
    loc, xy, water = state(g)
    for _ in range(4):
        g.press(key, 3, 35)
        if not g.unlocked():
            g.press(0, 160, 0)
            g.chat()
        if (g.location(), g.position()) != (loc, xy):
            break
    check(g, room or loc, x, y, water if surf is None else surf)
    g.meta["passos"].append([len(g.inputs), key, *state(g)])


def cold(g, tag):
    before = state(g)
    row = g.cold(tag)
    assert state(g) == before
    row.update(entrada=len(g.inputs), surf=g.surfing())
    g.meta["saves"].append(row)
    photo(g, tag + "-continue")


def route(g, old):
    for x, y, tag in [(10, 40, "03"), (4, 47, "03-sul")]:
        start(g, ROUTE, x, y, True)
        photo(g, tag + ("-antes" if old else "-depois"))
    for y in (42, 43):
        start(g, ROUTE, 6, y, True)
        if old:
            g.press(RIGHT, 24, 42)
            check(g, ROUTE, 6, y, True)
            continue
        move(g, RIGHT, 7, y)
        if y == 42:
            cold(g, "03-baia")
        move(g, RIGHT, 8, y)
        move(g, LEFT, 7, y)
        move(g, LEFT, 6, y)
    start(g, ROUTE, 1, 47, True)
    if old:
        g.press(DOWN, 24, 42)
        check(g, ROUTE, 1, 47, True)
        return
    move(g, DOWN, 1, 48)
    move(g, RIGHT, 2, 48)
    photo(g, "03-sul-volta")
    move(g, LEFT, 1, 48)
    move(g, UP, 1, 47)


def sea(g):
    start(g, ROUTE, 1, 35, True)
    move(g, LEFT, 0, 35)
    photo(g, "03-oeste")
    move(g, LEFT, 7, 4, (92, 69))
    cold(g, "03-mar")
    move(g, RIGHT, 0, 35, ROUTE)
    move(g, RIGHT, 1, 35)
    photo(g, "03-volta")
    start(g, PAL, 8, 28, True)
    move(g, DOWN, 8, 29)
    photo(g, "12-sul")
    move(g, DOWN, 8, 0, (37, 39))
    cold(g, "12-rota21")
    move(g, UP, 8, 29, PAL)
    move(g, UP, 8, 28)
    photo(g, "12-volta")


def walk(g, old):
    start(g, PAL, 13, 26, False)
    if old:
        g.press(DOWN, 60, 42)
        check(g, PAL, 13, 26, False)
        photo(g, "12-antes")
        return
    move(g, DOWN, 13, 27)
    photo(g, "12-depois")
    cold(g, "12-pallet")
    move(g, UP, 13, 26)
    move(g, DOWN, 13, 27)
    for x in range(14, 18):
        move(g, RIGHT, x, 27)
    g.press(RIGHT, 12, 42)
    check(g, PAL, 17, 27, False)
    photo(g, "12-copas")
    for x in range(16, 12, -1):
        move(g, LEFT, x, 27)
    move(g, UP, 13, 26)


def bridge(g, surf, old):
    tag = "05-surf" if surf else "05-pe"
    if surf:
        start(g, PAL, 17, 25, True)
        move(g, RIGHT, 18, 25)
        g.press(UP, 1, 42)
    else:
        start(g, PAL, 18, 26, False)
        move(g, UP, 18, 25)
    check(g, PAL, 18, 25, surf)
    photo(g, tag + ("-antes" if old else "-depois"))
    cold(g, tag + ("-base" if old else ""))
    check(g, PAL, 18, 25, surf)
    if old:
        return
    if surf:
        move(g, RIGHT, 19, 25)
        move(g, LEFT, 18, 25)
        move(g, LEFT, 17, 25)
        photo(g, "05-retorno")
    else:
        move(g, UP, 18, 24)
        move(g, UP, 11, 14, (76, 41))
        photo(g, "05-porto")
        move(g, DOWN, 18, 24, PAL)
        move(g, DOWN, 18, 25)
        move(g, DOWN, 18, 26)
        photo(g, "05-saida")


def board(g):
    start(g, PAL, 17, 25, True)
    move(g, DOWN, 17, 26, surf=False)
    g.press(UP, 1, 45)
    g.press(1, 2, 100)
    g.chat()
    check(g, PAL, 17, 25, True)
    photo(g, "05-embarque")
    move(g, DOWN, 17, 26, surf=False)
    photo(g, "05-desembarque")


def migration(g, surf):
    check(g, PAL, 18, 25, surf)
    photo(g, "05-herdado-" + ("surf" if surf else "pe"))
    if surf:
        move(g, LEFT, 17, 25)
    else:
        move(g, DOWN, 18, 26)


def island(g, x, y):
    tag = f"agua-{x}-{y}"
    start(g, ISLAND, x, y + 1, False)
    move(g, UP, x, y)
    if x == 18:
        assert g.actors()["8"] == [17, 19]
        g.press(LEFT, 1, 42)
        g.press(1, 2, 90)
        photo(g, "elixir")
        g.chat()
        assert "8" not in g.actors()
    g.press(RIGHT, 20, 40)
    check(g, ISLAND, x, y, False)
    photo(g, tag + "-terra")
    g.press(1, 2, 100)
    g.chat()
    check(g, ISLAND, x + 1, y, True)
    move(g, RIGHT, x + 2, y)
    cold(g, tag + "-surf")
    move(g, LEFT, x + 1, y)
    move(g, LEFT, x, y, surf=False)
    move(g, DOWN, x, y + 1)
    move(g, LEFT, x - 1, y + 1)
    move(g, RIGHT, x, y + 1)
    photo(g, tag + "-volta")


def recover(g, x, y):
    check(g, ISLAND, x + 2, y, True)
    photo(g, f"antigo-{x}-mar")
    move(g, LEFT, x + 1, y)
    move(g, LEFT, x, y, surf=False)
    move(g, DOWN, x, y + 1)
    cold(g, f"antigo-{x}-terra")


def seed_view(g, room, x, y, surf, tag):
    start(g, room, x, y, surf)
    cold(g, tag)


def load_view(g, room, x, y, surf, tag):
    check(g, room, x, y, surf)
    key, delta = (RIGHT, (1, 0)) if surf else (DOWN, (0, 1))
    move(g, key, x + delta[0], y + delta[1])
    cold(g, tag)
    move(g, LEFT if surf else UP, x, y)


def run(core, ed, base, current, output, selected):
    output.mkdir(exist_ok=True, parents=True)
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    report = {}
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        early, late = tmp / "pallet.sav", tmp / "lilycove.sav"
        with ZipFile(ALERT.parent / "integracao-ia1-pos-210/provas/saves.zip") as ar:
            early.write_bytes(ar.read(f"{ed}/Pallet.sav"))
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as ar:
            late.write_bytes(ar.read("A/lilycove.sav"))

        def test(label, save, fn, *args, old=False):
            if selected and label not in selected:
                return
            print(ed, label, flush=True)
            rom = ((base if old else current) / name).resolve()
            g = Regional(core, rom, save, tmp, FIELD)
            g.output = output
            g.inputs, g.steps = [], []
            g.meta = dict(
                rom=digest(rom),
                save=digest(save),
                preparacoes=[],
                passos=[],
                saves=[],
                imagens=[],
                comandos=g.inputs,
            )
            try:
                g.fast_text()
                if save == late:
                    core.write16(core.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
                fn(g, *args)
                report[label] = g.meta
            finally:
                core.stop()

        for room, x, y, surf, tag in [
            (ROUTE, 6, 42, True, "03"),
            (PAL, 13, 26, False, "12"),
        ]:
            test(
                tag + "-original",
                late if surf else early,
                seed_view,
                room,
                x,
                y,
                surf,
                tag + "-original",
                old=True,
            )
            test(
                tag + "-migrado",
                output / (tag + "-original.sav"),
                load_view,
                room,
                x,
                y,
                surf,
                tag + "-migrado",
            )
        test("caminho-antigo", early, walk, True, old=True)
        test("caminho", early, walk, False)
        test("pedras-antigas", late, route, True, old=True)
        test("pedras", late, route, False)
        test("divisas", late, sea)
        test("embarque", late, board)
        for surf, mode in [(True, "surf"), (False, "pe")]:
            test(mode + "-base", late, bridge, surf, True, old=True)
            test(mode + "-migrado", output / f"05-{mode}-base.sav", migration, surf)
            test(mode, late, bridge, surf, False)
        for x, y in [(15, 8), (18, 19)]:
            test(f"margem-{x}", late, island, x, y)
            label = f"antigo-{x}"
            if selected and label not in selected:
                continue
            # O controle histórico grava em pleno mar e reinicia no par anterior.
            proof = reproduce(
                core, (base / name).resolve(), late, output, x, y, UP, True
            )
            assert digest(tmp / "reaberto.sav") == proof["save"]
            report[f"origem-{x}"] = dict(rom=digest(base / name), **proof)
            test(label, tmp / "reaberto.sav", recover, x, y)
    if not selected:
        (output / "campo.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=1) + "\n"
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O.")
    bridge_path, old, new, folder, edition, *selected = sys.argv[1:]
    core = ctypes.CDLL(bridge_path)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    run(core, edition, Path(old), Path(new), Path(folder) / edition, selected)
