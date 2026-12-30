"""#363 · Travessia de Sea080 a Coast25 pelo canal de Sea091 no mGBA."""

import ctypes
import json
import struct
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
game = run_path(str(ROOT / "mods/hoenn/gen1-4-dewford-praia/provar.py"))
SEA80, COAST26, SEA85 = (90, 80), (90, 89), (90, 85)
SEA91, SEA92, SEA94, SCENE16 = (95, 48), (90, 92), (95, 49), (90, 98)
COAST25, SEA81 = (90, 91), (90, 81)


def deep_water(g, check, step):
    # A passagem para cada santuário já foi testada pela IA 3. Aqui
    # contornamos o retângulo na superfície e testamos as quatro bordas.
    with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as project:
        layouts = {
            l["id"]: l
            for l in json.loads(project.read("data/layouts/layouts.json"))["layouts"]
        }
        for name, area, start in (
            ("Mares", (92, 14), "D"),
            ("Origens", (93, 67), "U"),
            ("Dimensoes", (93, 79), "D"),
            ("Profundezas", (94, 26), "D"),
            ("Abismo", (94, 55), "D"),
        ):
            data = json.loads(
                project.read(f"data/maps/JourneyAtlasDive{name}/map.json")
            )
            layout = layouts[data["layout"]]
            grid = list(
                struct.iter_unpack("<23H", project.read(layout["blockdata_filepath"]))
            )
            assert {
                (x, y)
                for y, row in enumerate(grid)
                for x, v in enumerate(row)
                if v == 0x114F
            } == {(x, y) for x in range(9, 14) for y in range(9, 12)}
            y = 12 if start == "D" else 8
            g.warp(area, 11, y)
            check("início", (*area, 11, y), name + "-fora")
            step(
                "U" if start == "D" else "D", area, 11, 10 + (1 if start == "D" else -1)
            )
            step("U" if start == "D" else "D", area, 11, 10, name + "-centro")
            x, y = 11, 10
            for key in "ULLRRRRDLLDLLRRRRULL":
                dx, dy = game["field"]["DIR"][key][1:]
                x, y = x + dx, y + dy
                step(key, area, x, y)
            assert (x, y) == (11, 10)
            for key, back in (("U", "D"), ("L", "R"), ("R", "L"), ("D", "U")):
                dx, dy = game["field"]["DIR"][key][1:]
                distance = 2 if dx else 1
                for _ in range(distance):
                    x, y = x + dx, y + dy
                    step(key, area, x, y)
                tile = grid[y + dy][x + dx]
                assert tile in (0x15F9, 0x1170)
                if tile == 0x1170:
                    x, y = x + dx, y + dy
                step(key, area, x, y, name + "-" + key)
                while (x, y) != (11, 10):
                    x, y = x - dx, y - dy
                    step(back, area, x, y)


def run(lib, roms, edition, out, dives=False):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / edition
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(
        ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip"
    ) as z:
        seed.write_bytes(z.read("A/lilycove.sav"))
    rom = roms / f"Pokemon-Journey-Gen1-4-{edition}.gba"
    log = {"rom": sha256(rom.read_bytes()).hexdigest(), "saves": {}, "passos": []}
    g = game["RoofRun"](c, rom, seed, folder, game["field"]["FIELD"])
    g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
    g.fast_text()

    def state():
        return (*g.location(), *g.position())

    def check(action, expected, photo, surf=True):
        if photo:
            c.frames(200, 0)  # esperar sair a placa com o nome da rota
        assert state() == expected and g.surfing() == surf and g.unlocked(), (
            action,
            expected,
            state(),
        )
        log["passos"].append([action, *expected, photo])
        if photo:
            Image.frombytes(
                "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
            ).convert("RGB").save(folder / f"{photo}.png")
            print(edition, photo, state(), flush=True)

    def step(key, area, x, y, photo=None, surf=True):
        old = state()
        for _ in range(2):  # a primeira pressão pode só virar o personagem
            g.press(game["field"]["DIR"][key][0], 7, 55)
            if not g.unlocked():
                g.resume_walk()
            if state() != old:
                break
        check(key, (*area, x, y), photo, surf)

    def restart(name):
        here = state()
        log["saves"][name] = g.save_continue(folder / f"{name}.sav")
        check("SAVE/Continue", here, name + "-continue")

    if dives:
        deep_water(g, check, step)
    else:
        # Um ponto de partida para todo o percurso de Surf.
        g.warp(SEA80, 1, 2)
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 500)  # repelente
        check("início", (*SEA80, 1, 2), "inicio")
        step("U", SEA80, 1, 1)
        step("U", SEA80, 1, 0, "agua-1")
        step("U", SEA80, 1, 0, "limite-1")
        step("L", SEA80, 0, 0, "agua-0")
        step("U", SEA80, 0, 0, "limite-0")
        step("R", SEA80, 1, 0)
        step("D", SEA80, 1, 1, "oeste")
        restart("oeste")
        step("R", COAST26, 0, 0, "leste")
        step("U", COAST26, 0, 0, "mata")
        step("R", COAST26, 0, 0, "recife")
        restart("leste")
        step("L", SEA80, 1, 1, "volta")
        for y in range(2, 9):
            step("D", SEA80, 1, y, f"oeste-{y}" if y in (4, 8) else None)
        step("D", SEA91, 1, 0, "canal")
        step("L", SEA91, 0, 0, "ponta")
        step("U", SEA80, 0, 8, "volta-80")
        step("D", SEA91, 0, 0)
        for x in range(1, 24):
            step("R", SEA91, x, 0, f"canal-{x}" if x in (2, 4, 6, 12, 23) else None)
            if x == 1:
                step("D", SCENE16, 69, 0, "sul-16")
                step("U", SEA91, x, 0, "volta-16")
            if x == 2:
                for y in reversed(range(1, 8)):
                    step("U", COAST26, 0, y, f"costa26-{y}" if y in (1, 7) else None)
                for u in range(1, 4):
                    step("R", COAST26, u, 1)
                step("U", COAST26, 3, 0, "curva26")
                step("R", SEA85, 0, 0, "lateral26")
                step("L", COAST26, 3, 0)
                step("D", COAST26, 3, 1)
                for u in (2, 1, 0):
                    step("L", COAST26, u, 1)
                for y in range(2, 8):
                    step("D", COAST26, 0, y)
                step("D", SEA91, x, 0, "volta-26")
            if x == 4:
                step("D", SEA94, 0, 0, "sul-94")
                step("U", SEA91, x, 0, "volta-94")
            if x == 6:
                step("U", SEA85, 0, 7, "norte-85")
                step("D", SEA91, x, 0, "volta-85")
        for x in range(25):
            step("R", SEA92, x, 0, f"leste-{x}" if x in (0, 16, 24) else None)
        for y in reversed(range(1, 8)):
            step("U", COAST25, 0, y, f"costa25-{y}" if y in (1, 7) else None)
        step("U", COAST25, 0, 1, "recife25")
        for u in range(1, 8):
            step("R", COAST25, u, 1)
        step("R", SEA81, 0, 2, "lateral25")
        step("L", COAST25, 7, 1, "curva25")
        for y in range(2, 8):
            step("D", COAST25, 7, y)
        step("D", SEA92, 31, 0, "volta-25")
        for x in reversed(range(31)):
            step("L", SEA92, x, 0)
        for x in reversed(range(24)):
            step("L", SEA91, x, 0, "volta-92" if x == 23 else None)
        step("U", SEA80, 0, 8, "fim")
        # A cerca da 13 e a mata da 14 separam a vista de terra do percurso de Surf.
        for route, x, y in ((32, 19, 56), (31, 35, 13)):
            area = (37, route)
            g.warp(area, x, y)
            check("início a pé", (*area, x, y), None, surf=False)
            step("D", area, x, y, f"rota{route - 18}", surf=False)
            step("R", area, x + 1, y, f"rota{route - 18}-leste", surf=False)
            step("L", area, x, y, surf=False)
    c.stop()
    with ZipFile(out / f"{edition}.zip", "w", ZIP_DEFLATED) as z:
        z.writestr("trajeto.json", json.dumps(log, ensure_ascii=False, indent=1))
        for name in log["saves"]:
            z.write(folder / f"{name}.sav", f"{name}.sav")
        for *_, name in log["passos"]:
            if name:
                z.write(folder / f"{name}.png", f"{name}.png")


if __name__ == "__main__":
    run(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        Path(sys.argv[4]),
        "--mergulho" in sys.argv[5:],
    )
