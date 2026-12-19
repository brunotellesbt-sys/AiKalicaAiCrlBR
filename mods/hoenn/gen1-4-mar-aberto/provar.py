"""Reproduzir o embarque, as divisas e o Continue pelo menu do mGBA."""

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


# origem, rumo, número de passos, lado bloqueado antes e depois da ida
CASES = {
    "barco": ((0, 19, 2, 47), "D", 2, "L", "L"),
    "rota105": ((0, 20, 7, 4), "U", 2, "", ""),
    "rota106": ((0, 21, 60, 2), "U", 1, "", "U"),
    "kanto": ((37, 38, 12, 3), "U", 1, "", "U"),
    "mar08": ((76, 8, 16, 44), "U", 1, "", "U"),
    "mar09": ((76, 9, 16, 39), "U", 1, "", "U"),
    "ilha40": ((92, 52, 21, 24), "U", 1, "", "U"),
    "ilha54": ((93, 21, 18, 24), "U", 1, "", "U"),
    "dimensoes": ((93, 79, 10, 9), "U", 1, "", "U"),
    "abismo": ((94, 55, 10, 9), "U", 1, "", "U"),
    "nadador": ((93, 9, 24, 11), "U", 2, "", ""),
    "profundezas": ((94, 26, 9, 12), "L", 1, "", "L"),
    "celadon": ((96, 9, 9, 34), "U", 2, "", ""),
    "canal": ((94, 16, 9, 3), "D", 0, "", ""),
}


def run(lib, base, updated, out, ed, selected):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def photo(name):
        Image.frombytes("RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)).convert(
            "RGB"
        ).save(folder / (name + ".png"))

    def boot(rom, battery):
        g = SeaRun(c, rom, battery, folder, field["FIELD"])
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    def state():
        assert g.unlocked() and g.surfing(), (tag, g.location(), g.position())
        return (*g.location(), *g.position())

    def cross(key, target):
        for _ in range(2):
            prev = state()
            g.press(field["DIR"][key][0], 7, 85)
            for _ in range(16):
                if g.unlocked():
                    break
                g.press(1, 2, 60)
            if state() != prev:
                break
        assert state() == target, (state(), target)

    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    old, new = base / name, updated / name
    results = {
        "rom": sha256(new.read_bytes()).hexdigest(),
        "origem": sha256(old.read_bytes()).hexdigest(),
        "casos": {},
    }
    for tag in selected or CASES:
        src, direction, n, wall, limit = CASES[tag]
        print(ed, tag, flush=True)
        before, after = (folder / (tag + suffix + ".sav") for suffix in ("-antes", "-depois"))
        g = boot(old, seed)
        # Apenas na bateria de teste, impedir encontros aleatórios durante a medição.
        c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 200)
        g.warp(src[:2], *src[2:])
        c.frames(80, 0)
        assert state() == src
        photo(tag + "-antes")
        first = g.save_continue(before)
        c.stop()
        g = boot(new, before)
        c.frames(80, 0)
        assert state() == src
        photo(tag + "-continue")
        path = [state()]
        if wall:
            field["step"](g, wall, True)
        if tag == "canal":
            route = (
                [(93, 93, 17, y) for y in range(22, 32)]
                + [(94, 16, 9, y) for y in range(7)]
                + [(94, 28, 11, y) for y in range(9)]
            )
            i = route.index(src)
            for key, steps in [("U", route[:i][::-1]), ("D", route[1:]), ("U", route[i:-1][::-1])]:
                for dest in steps:
                    cross(key, dest)
                    path.append(state())
            photo(tag + "-ida")
        else:
            for _ in range(n):
                field["step"](g, direction)
                path.append(state())
            if limit:
                field["step"](g, limit, True)
            photo(tag + "-ida")
            for _ in range(n):
                field["step"](g, field["BACK"][direction])
                path.append(state())
        assert state() == src
        second = g.save_continue(after)
        assert state() == src
        results["casos"][tag] = dict(
            ida_volta=path, antes=first, depois=second, bloqueios=wall + limit, retomada=state()
        )
        c.stop()
    (folder / "campo.json").write_text(json.dumps(results, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(folder.iterdir()):
            if path.name not in ("loaded.sav", "inicio.sav") and path.is_file():
                z.write(path, path.name)


if __name__ == "__main__":
    run(*(Path(s).resolve() for s in sys.argv[1:5]), sys.argv[5], sys.argv[6:])
