"""Percursos de Lavender Port no mGBA com saves de menu, sem editar as baterias."""

import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "tools/hoenn"), str(HERE.parent / "lavender/transferencia")]
from partidas import tile, FLAGS, latest_save_block
from teste import play, screen, at, place, PORT, COAST, mount, paddle
from panoramas import panorama
from types import SimpleNamespace

PACK = ROOT / "mods/hoenn/gen1-4-lavender-norte"
CASES = {
    "fim": (PORT, 4, 0),
    "teste": (PORT, 4, 2),
    "meio": (PORT, 5, 7),
    "borda": (PORT, 6, 13),
    "madeira": (PORT, 5, 14),
    "surf": (PORT, 3, 8),
    "norte": (COAST, 4, 7),
    "leste": (PORT, 7, 1),
}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def photo(g, folder, label, room, xy, water):
    at(g, room, xy, water)
    assert g.var(0x40DC) == 13
    assert g.c.read8(0x02001560) & 9 == (8 if water else 1)
    assert tile(g.c, *xy) == (0x112B if water else 0x32F3)
    g.c.frames(120, 0)
    screen(g.c).save(folder / (label + ".png"))


def window(g):
    if g.location() == PORT:
        for y in range(28):
            for x in (4, 5, 6):
                assert tile(g.c, x, y) == (0x112B if y < 14 else 0x32F3), (x, y)
    else:
        assert g.location() == COAST
        for j in range(8, 14):
            for i in (5, 6, 7):
                assert tile(g.c, i, j) == 0x112B, (i, j)


def record(lib, base, folder, out, ed, *, target=PACK):
    core = ctypes.CDLL(str(lib.resolve()))
    core.image.restype = ctypes.c_void_p
    ref = json.loads((PACK / "manifest.json").read_bytes())[ed]
    name = "Pokemon-Journey-Gen1-4-" + ed + ".gba"
    old, rom = base / name, folder / name
    current = json.loads((target / "manifest.json").read_bytes())[ed]
    assert digest(old) == ref["parent_sha256"] and digest(rom) == current["rom_sha256"]
    seed = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (ed.lower() + "-24-insignias.sav")
    )
    dest = out / ed
    dest.mkdir(parents=True, exist_ok=True)
    report = {
        "parent": digest(old),
        "rom": digest(rom),
        "seed": digest(seed),
        "cases": {},
        "lanes": {},
    }
    with TemporaryDirectory() as td:
        tmp = Path(td)
        for label, (room, x, y) in CASES.items():
            file = dest / (label + "-antigo.sav")
            wet = room == COAST or not 4 <= x <= 6
            with play(core, old, seed, tmp) as g:
                place(g, room, (x, y))
                at(g, room, (x, y), wet)
                g.save_continue(file)
                photo(g, dest, label + "-antes", room, (x, y), wet)
            initial = latest_save_block(file.read_bytes())
            expected = (x, 14) if room == PORT and 4 <= x <= 6 and y < 14 else (x, y)
            with play(core, rom, file, tmp) as g:
                photo(g, dest, label + "-depois", room, expected, wet)
                window(g)
                origin = g.c.read32(0x030052CC)
                assert (g.c.read16(origin), g.c.read16(origin + 2)) == expected
                if wet:
                    paddle(g, "up", 1)
                    paddle(g, "down", 1)
                else:
                    g.walk("down", 1)
                    g.walk("up", 1)
                at(g, room, expected, wet)
                new = dest / (label + "-novo.sav")
                g.save_continue(new)
                photo(g, dest, label + "-continue", room, expected, wet)
                window(g)
                assert initial[FLAGS] == latest_save_block(new.read_bytes())[FLAGS]
                report["cases"][label] = dict(
                    room=room,
                    old=[x, y],
                    loaded=expected,
                    water=wet,
                    again=g.position(),
                )
            print(ed, label, expected, "OK", flush=True)
        for x in (4, 5, 6):
            key = str(x)
            with play(core, rom, seed, tmp) as g:
                place(g, PORT, (x, 28))
                g.walk("up", 14)
                photo(g, dest, key + "-ponta", PORT, (x, 14), False)
                g.press(64, hold=14, wait=40)
                at(g, PORT, (x, 14))
                mount(g, "up")
                at(g, PORT, (x, 13), True)
                paddle(g, "up", 11)
                at(g, PORT, (x, 2), True)
                save = dest / (key + "-mar.sav")
                g.save_continue(save)
                photo(g, dest, key + "-agua", PORT, (x, 2), True)
                window(g)
                paddle(g, "up", 2)
                at(g, PORT, (x, 0), True)
                if x == 4:
                    paddle(g, "up", 1)
                    photo(g, dest, key + "-vizinho", COAST, (5, 7), True)
                    g.save_continue(dest / "divisa.sav")
                    window(g)
                    at(g, COAST, (5, 7), True)
                    paddle(g, "down", 1)
                else:
                    g.press(64, hold=14, wait=40)
                at(g, PORT, (x, 0), True)
                paddle(g, "down", 13)
                g.walk("down", 1)
                photo(g, dest, key + "-retorno", PORT, (x, 14), False)
                g.walk("down", 14)
                at(g, PORT, (x, 28))
                report["lanes"][key] = dict(walk=14, surf=[x, 2], back=g.position())
            print(ed, key, "OK", flush=True)
        for label, path in [("antes", old), ("depois", rom)]:
            with play(core, path, seed, tmp) as g:
                cart = SimpleNamespace(
                    map_ids={1: PORT},
                    symbols={"porto": 1},
                    terrain=lambda k: (64, 60, None),
                )
                panorama(g, cart, "porto").save(dest / (label + ".png"))
    report["files"] = {
        p.name: digest(p)
        for p in sorted(dest.iterdir())
        if p.suffix in (".png", ".sav")
    }
    (dest / "resultado.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python sem -O")
    lib, base, folder, out, ed = sys.argv[1:]
    record(Path(lib), Path(base).resolve(), Path(folder).resolve(), Path(out), ed)
