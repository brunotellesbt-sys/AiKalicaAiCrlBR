"""Reabre a costa do #215, grava nos 14 vestíbulos e reúne as partidas das Ligas."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IA4 = ROOT / "Aqui/provas-gen1-4/ia4"
LUA = ROOT / "Aqui/provas-gen1-4/ia3/lua"
LEAGUE = ROOT / "Aqui/provas-ia2-gen1-4/crise-sootopolis"
PACK = ROOT / "mods/hoenn/gen1-4-escadas-ligas"
sys.path[:0] = [str(IA4 / "vestibulos"), str(ROOT / "tools/hoenn")]
from salas import HALLS, place, play
from teste import at, campaign_maps, check_grid, rows, transfer

GRID = 0x03002610
SEA = (90, 0)


def digest(data):
    return sha256(data).hexdigest()


def border(c, x):
    width, height, ptr = (c.read32(GRID + i) for i in (0, 4, 8))
    assert ptr and width > x + 7 and height > 6
    return c.read16(ptr + 2 * (6 * width + x + 7))


def shore(core, rom, ed, tmp, keep):
    with ZipFile(LUA / "compatibilidade.zip") as z:
        prior = json.loads(z.read(ed + ".json"))
        for x, old in enumerate(prior["cases"], 1):
            seed = tmp / "seed.sav"
            seed.write_bytes(z.read(f"{ed}/{x}-campanha.sav"))
            assert old["public"] == digest(seed.read_bytes())
            with play(core, rom, seed, tmp) as g:
                for attempt in range(2):
                    at(g, SEA, (x, 0), True)
                    assert g.var(0x40dc) == 12 and border(core, x) == 0x3ff
                    g.press(64, 28, 40)
                    at(g, SEA, (x, 0), True)
                    if not attempt:
                        battery = tmp / "shore.sav"
                        g.save_continue(battery)
                keep(f"Surf/Porto-{x}.sav", battery.read_bytes())
                print(ed, "Sea000", x, "Continue", flush=True)


def halls(core, rom, ed, tmp, keep):
    seed = ROOT / "Aqui/provas-ia2-gen1-4/24-insignias" / f"{ed.lower()}-24-insignias.sav"
    proof = json.loads((PACK / "native" / f"{ed}.json").read_bytes())
    records = [r for r in rows() if r["parent"].startswith("JourneySanctuary")]
    cart = campaign_maps(rom.read_bytes(), records)
    for n, entry in zip(HALLS, proof["routes"], strict=True):
        room = (83, n)
        assert list(room) == entry["room"]
        save = tmp / "stairs.sav"
        with play(core, rom, seed, tmp) as g:
            place(g, room, (13, 19))
            g.save_continue(save)
            at(g, room, (13, 19))
            assert check_grid(g, cart, entry["name"]) == 484
            transfer(g, 16, tuple(entry["outside"]))
            assert g.position() == tuple(entry["exit"])
            transfer(g, 64, room)
            at(g, room, (14, 19))
            assert check_grid(g, cart, entry["name"]) == 484
            keep(f"Escadas/83-{n:02}.sav", save.read_bytes())
            print(ed, room, "saída e reentrada", flush=True)


def run(ed, games, core, out):
    rom = games / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    meta = json.loads((PACK / "manifest.json").read_bytes())[ed]
    assert digest(rom.read_bytes()) == meta["rom_sha256"]
    files = {}
    with ZipFile(out / f"{ed}.zip", "w", compression=ZIP_DEFLATED) as archive:
        def keep(name, data):
            assert name not in files and len(data) == 131072
            files[name] = digest(data)
            archive.writestr(name, data)

        with TemporaryDirectory() as td:
            shore(core, rom, ed, Path(td), keep)
            halls(core, rom, ed, Path(td), keep)
        for label, folder, src in (("Lorelei", "lorelei-publica", "entrada.sav"),
                                   ("Dois-titulos", "segundo-hall", "dois-titulos.sav")):
            with ZipFile(LEAGUE / folder / f"{ed}.zip") as z:
                for order in "AB":
                    keep(f"Ligas/{label}-{order}.sav", z.read(f"{order}/{src}"))
        assert len(files) == 24
        archive.writestr("partidas.json", json.dumps(dict(rom=meta["rom_sha256"], saves=files), indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("games", "bridge", "out"):
        p.add_argument(arg, type=Path)
    p.add_argument("ed", choices=["Normal", "Hard"])
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(a.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    run(a.ed, a.games.resolve(), core, a.out)
