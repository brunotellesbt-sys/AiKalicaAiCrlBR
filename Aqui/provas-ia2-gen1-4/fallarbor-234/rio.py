"""Reabre os três saves por edição da Rota 114. O caso 10 continua em aberto."""

import ctypes
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "rota114"))
from cachoeira import (
    ROOM,
    load,
    moves,
    check,
    falls,
    cold,
    path,
    digest,
    photo,
    LEFT,
    DOWN,
)


def verify(c, ed, roms, out):
    rom = (roms / f"Pokemon-Journey-Gen1-4-{ed}.gba").resolve()
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp, ZipFile(HERE / "rota114/campo.zip") as z:
        seed = Path(tmp) / "jogo.sav"
        original = json.loads(z.read(ed + "/registro.json"))
        for row in original["saves"]:
            tag = row["map_id"]
            seed.write_bytes(z.read(ed + "/" + row["arquivo"]))
            g = load(c, rom, out, seed)
            try:
                g.meta["rom"] = digest(rom)
                assert g.meta["save"] == row["save_sha256"]
                check(g, ROOM, *row["depois_continue"], True)
                assert moves(g)[0] == (133 if tag == "oeste" else 127)
                photo(g, tag + "-entrada")
                if tag == "alto":
                    for _ in range(4):
                        g.press(DOWN, 3, 35)
                        if g.position()[1] != 9:
                            break
                    g.press(0, 90, 0)
                    check(g, ROOM, 11, 13, True)
                    path(g, "DDD" + "L" * 11)
                if tag == "volta":
                    path(g, "R" * 9 + "UU")
                    for x in (9, 10, 11, 12):
                        falls(g, x)
                        if x < 12:
                            path(g, "R")
                    path(g, "LDD" + "L" * 11)
                check(g, ROOM, 0, 16, True)
                cold(g, tag + "-fim")
                g.press(LEFT, 60, 40)
                check(g, ROOM, 0, 16, True)
                photo(g, tag + "-bloqueio")
                (out / (tag + ".json")).write_text(json.dumps(g.meta, indent=1) + "\n")
                print(ed, tag, "bloqueio reproduzido em (0,16)", flush=True)
            finally:
                c.stop()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Execute sem -O.")
    lib, roms, out = sys.argv[1:]
    c = ctypes.CDLL(lib)
    c.image.restype = ctypes.c_void_p
    c.read32.restype = ctypes.c_uint32
    for ed in ("Normal", "Hard"):
        verify(c, ed, Path(roms), Path(out) / ed)
