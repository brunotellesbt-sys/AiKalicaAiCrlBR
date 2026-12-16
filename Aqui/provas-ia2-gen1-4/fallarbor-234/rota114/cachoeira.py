"""Controle negativo do #254. Reproduz a saída bloqueada e atravessa a queda nos dois sentidos."""

import struct
import sys
from pathlib import Path
import ctypes
from tempfile import TemporaryDirectory
import json
from zipfile import ZipFile

sys.path.insert(0, str(Path.cwd() / "Aqui/provas-ia2-gen1-4/costa-234"))
from costa import (
    BASE,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    load,
    start,
    check,
    photo,
    move,
    digest,
    cold,
    path,
)


sys.path.insert(0, str(Path.cwd() / "mods/hoenn/gen1-4-dewford-ivs"))
from test_services import Services, PARTY


def moves(g):
    return struct.unpack("<4H", Services(g).block(PARTY, 1)[2][:8])


def falls(g, x):
    check(g, ROOM, x, 14, True)
    move(g, UP, x, 13)
    photo(g, f"base-{x}")
    g.press(1, 2, 90)
    assert not g.unlocked()
    photo(g, f"pergunta-{x}")
    for _ in range(30):
        g.press(1, 2, 36)
        if g.position()[1] < 10 and g.unlocked():
            break
    check(g, ROOM, x, 9, True)
    photo(g, f"alto-{x}")
    if x == 11:
        cold(g, "alto")
        assert moves(g)[0] == 127
    for _ in range(4):
        g.press(DOWN, 3, 35)
        if g.position()[1] != 9:
            break
    g.press(0, 90, 0)
    photo(g, f"descida-{x}")

    check(g, ROOM, x, 13, True)
    move(g, DOWN, x, 14)


ROOM = (0, 29)


def run(c, ed, out):
    out.mkdir(exist_ok=True, parents=True)
    rom = (Path("roms") / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    with TemporaryDirectory() as folder:
        seed = Path(folder) / "origem.sav"
        with ZipFile(BASE / f"ilhas-228/balcao/{ed}.zip") as z:
            seed.write_bytes(z.read("A/lilycove.sav"))
        g = load(c, rom, out, seed)
        try:
            g.meta["rom"] = digest(rom)
            reference = Path("mods/hoenn/gen1-4-costa-234/manifest.json")
            assert g.meta["rom"] == json.loads(reference.read_bytes())[ed]["rom_sha256"]
            assert g.progress()["insignias"] == [255] * 3
            c.write16(c.read32(0x030052CC) + 0x2198 + 2 * 0x21, 250)
            start(g, ROOM, 11, 13, True)
            photo(g, "queda")
            path(g, "DDDLLLLLLLLLLL")
            check(g, ROOM, 0, 16, True)
            g.press(LEFT, 60, 40)
            check(g, ROOM, 0, 16, True)
            photo(g, "limite")
            cold(g, "oeste")
            for y in (16, 17, 18):
                target = 0 if y == 16 else 1
                if y == 17:
                    move(g, RIGHT, 1, 16)
                if y != 16:
                    move(g, DOWN, 1, y)
                g.press(LEFT, 60, 40)
                check(g, ROOM, target, y, True)
                photo(g, "limite-" + str(y))
            path(g, "URRRRRRRRRRUUU")
            check(g, ROOM, 11, 14, True)
            photo(g, "retorno")
            g.meta["antes"] = moves(g)
            assert g.meta["antes"] == (133, 58, 57, 249)
            # Primeiro golpe de Swampert na cópia de teste. Manter Surf.
            Services(g).native(0x0820E738, 0, 127, 0)
            g.meta["depois"] = moves(g)
            assert g.meta["depois"] == (127, 58, 57, 249)
            path(g, "LL")
            for x in range(9, 13):
                falls(g, x)
                if x < 12:
                    move(g, RIGHT, x + 1, 14)
            path(g, "LDD" + "L" * 11)
            check(g, ROOM, 0, 16, True)
            cold(g, "volta")
            g.press(LEFT, 60, 40)
            check(g, ROOM, 0, 16, True)
            photo(g, "bloqueio-final")
            g.meta["saida"] = [g.position(), g.location(), g.unlocked(), g.surfing()]
            print(ed, g.meta["saida"], flush=True)
        finally:
            (out / "registro.json").write_text(json.dumps(g.meta, indent=1) + "\n")
            c.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O.")
    lib, out = sys.argv[1:]
    if Path(out).exists():
        raise SystemExit("Use uma pasta nova para preservar as provas.")
    c = ctypes.CDLL(lib)
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    for ed in ["Normal", "Hard"]:
        run(c, ed, Path(out) / ed)
