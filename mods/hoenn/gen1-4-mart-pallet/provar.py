"""Compra e retorno ao cais de Pallet nas duas edições, com Continue no mGBA."""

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


class MartRun(field["Regional"]):
    boot = title["FireRun"].boot


def run(lib, base, updated, out, ed):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip") as z:
        seed.write_bytes(z.read(ed + "/2/RED/jogo.sav"))

    def photo(name):
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(c.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (name + ".png"))

    def boot(rom, battery):
        g = MartRun(c, rom, battery, folder, field["FIELD"])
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
    sys.path.insert(0, str(HERE.parent / "gen1-4-dewford-ivs"))
    from test_services import Services, MART

    def walk(path):
        for letter in path:
            key, dx, dy = field["DIR"][letter]
            start = state()
            for _ in range(2):
                g.press(key, 7, 44)
                if state() != start:
                    break
            assert (
                state() == (*start[:2], start[2] + dx, start[3] + dy) and g.unlocked()
            ), (start, letter, state())

    def door(key, expected):
        for _ in range(2):
            g.press(key, 7, 225)
            if state() == expected:
                break
        assert state() == expected and g.unlocked(), state()

    oldsave = folder / "pallet.sav"
    g = boot(old, seed)
    g.warp((37, 0), 6, 19)
    c.frames(140, 0)
    photo("antes")
    assert state() == (37, 0, 6, 19)
    result["antigo"] = g.save_continue(oldsave)
    c.stop()
    g = boot(new, oldsave)
    c.frames(80, 0)
    assert state() == (37, 0, 6, 19)
    photo("depois")
    walk("UUUDDDDDDLL")
    photo("fachada")
    door(64, (96, 13, 4, 7))
    photo("interior")
    walk("UUUU")
    g.press(32, 2, 18)
    photo("balcao")
    s = Services(g)
    assert all(not g.flag(bank + j) for bank in (0xB5D, 0x1AB0) for j in range(8))
    s.until(0x08213D29)
    c.frames(100, 0)
    photo("estoque")
    data = c.read32(MART + 8)
    stock = [c.read16(data + 2 * i) for i in range(c.read16(MART + 12))]
    result["itens"] = stock
    assert stock == [1, 28, 43, 44, 47, 45, 120, 114, 115, 116]
    result["compra"] = s.buy_cap(stock, 28, 200)
    photo("compra")
    s.close()
    result["loja"] = g.save_continue(folder / "mart.sav")
    assert state() == (96, 13, 4, 3)
    photo("continue")
    assert [s.balance(), s.quantity(28)] == [
        result["compra"]["saldo"][1],
        result["compra"]["quantidade"][1],
    ]
    walk("DDDD")
    for x in (4, 3, 5):
        if x != 4:
            door(64, (96, 13, 4, 7))
            walk("L" if x == 3 else "R")
            g.press(128, 7, 100)
            assert state() == (96, 13, x, 7)
            walk("R" if x == 3 else "L")
        door(128, (37, 0, 4, 22))
        c.frames(80, 0)
        photo(f"saida-{x}")
    walk("RRUUUUUU")
    assert state() == (37, 0, 6, 16)
    photo("acesso")
    result["retorno"] = state()
    c.stop()
    print(ed, result, flush=True)
    (folder / "campo.json").write_text(json.dumps(result, indent=2) + "\n")
    with ZipFile(out / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
        for f in sorted(folder.iterdir()):
            if f.suffix in (".png", ".json", ".sav") and f.name not in (
                "inicio.sav",
                "loaded.sav",
                "porta.png",
            ):
                z.write(f, f.name)


if __name__ == "__main__":
    run(*(Path(a).resolve() for a in sys.argv[1:5]), sys.argv[5])
