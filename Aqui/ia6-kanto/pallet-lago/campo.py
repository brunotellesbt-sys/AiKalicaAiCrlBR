"""Reprodução no mGBA usando bateria antiga e entradas do controle."""
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
old = run_path(str(HERE.parent / "margens/campo.py"))
Regional, FIELD, step = [old[k] for k in ("Regional", "FIELD", "step")]
CITY, ROUTE = (37, 0), (37, 39)


def hat(path):
    with Image.open(path) as image:
        return [image.getpixel((x, y)) for y in range(68, 73) for x in range(116, 124)]


def check(g, place, pos, water=False):
    assert g.unlocked() and g.location() == place, (g.location(), place)
    assert (g.position(), g.surfing()) == (pos, water), (g.position(), pos, water)


def run(lib, folder, edition, previous, current):
    c = ctypes.CDLL(str(lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    folder.mkdir(parents=True, exist_ok=True)
    rom = f"Pokemon-Journey-Gen1-4-{edition}.gba"
    seed = folder / "inicio.sav"
    with ZipFile(ROOT / f"Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{edition}.zip") as z:
        seed.write_bytes(z.read("A/lilycove.sav"))

    def boot(base, save):
        g = Regional(c, (base / rom).resolve(), save.resolve(), folder, FIELD)
        g.output, g.inputs, g.steps, g.meta = folder, [], [], {}
        g.fast_text()
        return g

    log = dict(edicao=edition, origem=sha256((previous/rom).read_bytes()).hexdigest(),
               rom=sha256((current/rom).read_bytes()).hexdigest())
    for name, x, y, key, dest in [
        ("sul", 22, 28, "U", (22, 27)),
        ("lago", 14, 26, "L", (13, 26)),
        ("leste", 24, 25, "D", (24, 26)),
    ]:
        g = boot(previous, seed)
        g.warp(CITY, x, y)
        c.frames(70, 0)
        step(g, key)
        check(g, CITY, dest)
        g.photo(name+"-antes")
        if name == "leste":
            step(g, "D", True)
            step(g, "R", True)
        battery = folder / (name+"-antigo.sav")
        old_sha = g.save_continue(battery)
        c.stop()
        g = boot(current, battery)
        c.frames(80, 0)
        check(g, CITY, dest)
        step(g, old["BACK"][key])
        step(g, key)
        check(g, CITY, dest)
        g.photo(name)
        if name == "lago":
            step(g, "D")
            check(g, CITY, (13, 27))
            g.photo("passo")
            step(g, "U")
            check(g, CITY, dest)
        if name == "leste":
            for k in "DDRUUL":
                step(g, k)
            check(g, CITY, dest)
        new_sha = g.save_continue(folder / (name+"-novo.sav"))
        check(g, CITY, dest)
        log[name] = dict(posicao=dest, bateria_antiga=old_sha, bateria_nova=new_sha)
        c.stop()
        print(edition, name, dest, flush=True)

    # Baterias do #288 na bacia, dos dois lados e debaixo do antigo acesso.
    for name, x, y, key in [
        ("tablado", 17, 25, "R"), ("direita", 20, 25, "L"),
        ("esquerda", 16, 25, "R"), ("fundo", 22, 20, "D"),
        ("ponta", 11, 23, "D"),
    ]:
        g = boot(previous, seed)
        g.warp(CITY, x, y)
        c.frames(70, 0)
        check(g, CITY, (x, y), True)
        dest = step(g, key)
        check(g, CITY, dest, True)
        g.photo(name+"-antes")
        battery = folder / (name+"-antigo.sav")
        old_sha = g.save_continue(battery)
        c.stop()
        g = boot(current, battery)
        c.frames(80, 0)
        check(g, CITY, dest)
        g.photo(name)
        step(g, "D")
        step(g, "U")
        check(g, CITY, dest)
        new_sha = g.save_continue(folder / (name+"-novo.sav"))
        check(g, CITY, dest)
        log[name] = dict(posicao=dest, bateria_antiga=old_sha, bateria_nova=new_sha, surf=[True,False])
        c.stop()
        print(edition, name, dest, flush=True)

    g = boot(current, seed)
    for name, x, y, keys, water in [
        ("margem", 11, 26, "R"*14+"L"*14, False),
        ("gramado", 25, 24, "DDDD!DLLLLLLLRRRRRRRUUUU", False),
        ("lateral", 23, 26, "UUUUDDDD", False),
        ("acesso", 18, 26, "UUDD", False),
        ("piso", 11, 25, "R"*12+"L"*12, False),
        ("lado", 22, 25, "U"*8+"L"*7+"R"*7+"D"*8, False),
        ("canal", 10, 23, "DDDDDDUUUUUU", True),
        ("referencia", 14, 27, "LR", False),
    ]:
        g.warp(CITY, x, y)
        c.frames(70, 0)
        check(g, CITY, (x, y), water)
        wall, moves = False, []
        for key in keys:
            if key == "!":
                wall = True
                continue
            pos = step(g, key, wall)
            check(g, CITY, pos, water)
            moves.append(pos)
            wall = False
            if (name, len(moves)) in [("referencia", 1), ("gramado", 4), ("acesso", 1), ("canal", 2)]:
                g.photo(name)
        check(g, CITY, (x, y), water)
        log[name] = dict(origem=(x, y), surf=water, teclas=keys, passos=moves)
        print(edition, name, len(moves), flush=True)

    for name, x, y, key in [("desembarque", 10, 25, "R"), ("madeira", 11, 23, "D")]:
        g.warp(CITY, x, y)
        c.frames(70, 0)
        check(g, CITY, (x, y), True)
        g.photo(name+"-surf")
        dest = step(g, key)
        check(g, CITY, dest)
        g.photo(name)
        log[name] = dict(agua=(x, y), terra=dest)

    g.warp(CITY, 18, 26)
    c.frames(70, 0)
    step(g, "U")
    step(g, "U")
    g.press(64, 7, 210)
    print("porta", g.location(), g.position(), flush=True)
    assert g.location() == (76, 41) and not g.surfing()
    g.photo("dentro")
    g.press(128, 7, 210)
    print("saida", g.location(), g.position(), flush=True)
    check(g, CITY, (18, 24))
    step(g, "D")
    step(g, "D")
    check(g, CITY, (18, 26))
    log["porto"] = "ida e volta"
    c.stop()
    # Testar também o recorte de Pallet que o Continue restaura na Rota 21.
    g = boot(previous, seed)
    g.warp(ROUTE, 10, 0)
    c.frames(70, 0)
    check(g, ROUTE, (10, 0), True)
    g.photo("cerca-antes")
    battery = folder / "cerca-antigo.sav"
    old_sha = g.save_continue(battery)
    c.stop()
    g = boot(current, battery)
    c.frames(80, 0)
    check(g, ROUTE, (10, 0), True)
    g.photo("cerca")
    for _ in range(2):
        g.press(64, 7, 95)
        if g.location() == CITY:
            break
    check(g, CITY, (10, 29), True)
    g.photo("cerca-norte")
    new_sha = g.save_continue(folder / "cerca-novo.sav")
    check(g, CITY, (10, 29), True)
    log["cerca"] = dict(posicao=(10, 0), bateria_antiga=old_sha, bateria_nova=new_sha)
    for key, place, pos in [(128, ROUTE, (10, 0)), (64, CITY, (10, 29))]:
        for _ in range(2):
            g.press(key, 7, 95)
            if g.location() == place:
                break
        check(g, place, pos, True)
    log["rota21"] = "ida e volta"
    c.stop()
    expected = hat(folder / "referencia.png")
    assert hat(folder / "lago.png") == expected
    diff = sum(a != b for a, b in zip(hat(folder / "lago-antes.png"), expected))
    log["pixels_diferentes_antes_apos"] = [diff, 0]
    (folder / "prova.json").write_text(json.dumps(log, ensure_ascii=False, indent=1)+"\n")
    print(edition, "OK", diff, flush=True)


if __name__ == "__main__":
    lib, folder, ed, base, final = sys.argv[1:]
    run(Path(lib), Path(folder).resolve(), ed, Path(base), Path(final))
