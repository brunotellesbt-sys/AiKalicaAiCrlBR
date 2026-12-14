"""Teste de SAVE e Continue com os 24 pontos de partida por edição do #221."""
import argparse
import ctypes
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from partidas_ia1 import HERE, ROOT, PACK, at, border, digest, play
from test_lavender_save_migration import latest_save_block

CURRENT = ROOT / "mods/hoenn/gen1-4-golpes-iniciais/rivais"
HALLS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 15, 17)
POINTS = {
    **{f"Escadas/83-{n:02}.sav": (13, 19, 83, n) for n in HALLS},
    **{f"Surf/Porto-{x}.sav": (x, 0, 90, 0) for x in range(1, 7)},
    "Ligas/Lorelei-A.sav": (6, 7, 35, 75),
    "Ligas/Lorelei-B.sav": (6, 7, 35, 75),
    "Ligas/Dois-titulos-A.sav": (5, 9, 0, 9),
    "Ligas/Dois-titulos-B.sav": (6, 5, 1, 4),
}


def battery(data, name):
    assert len(data) == 131072
    block = latest_save_block(data)
    assert struct.unpack_from("<hhBB", block) == POINTS[name]
    assert struct.unpack_from("<H", block, 0x2198 + 2 * 0xDC)[0] == 12
    titles = [bool(block[0x1E30 + i // 8] & 1 << (i % 8)) for i in (0xB5A, 0x1AC2)]
    if name.startswith("Ligas/"):
        assert titles == [name != "Ligas/Lorelei-B.sav", name != "Ligas/Lorelei-A.sav"]
    return titles


def reopen(core, folder, ed, tmp, *, manifest=CURRENT / "manifest.json"):
    rom = folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    sha = digest(rom.read_bytes())
    assert sha == json.loads(manifest.read_bytes())[ed]["rom_sha256"]
    report = {}
    with ZipFile(HERE / "provas" / f"{ed}.zip") as archive:
        index = json.loads(archive.read("partidas.json"))
        assert index["rom"] == json.loads((PACK / "manifest.json").read_bytes())[ed]["rom_sha256"]
        assert set(index["saves"]) == set(POINTS)
        for name, (x, y, group, room) in POINTS.items():
            src, dest = tmp / "inicio.sav", tmp / "depois.sav"
            raw = archive.read(name)
            assert digest(raw) == index["saves"][name]
            titles = battery(raw, name)
            src.write_bytes(raw)
            with play(core, rom, src, tmp) as run:
                for repeat in (False, True):
                    if repeat:
                        run.save_continue(dest)
                        assert battery(dest.read_bytes(), name) == titles
                    at(run, (group, room), (x, y), group == 90)
                    assert run.var(0x40DC) == 12
                    if group == 90:
                        assert border(core, x) == 0x3FF
                        run.press(64, 28, 40)
                        at(run, (90, 0), (x, y), True)
            report[name] = dict(entrada=digest(raw), gravacao=digest(dest.read_bytes()), titulos=titles)
            print(ed, name, flush=True)
    return dict(rom=sha, partidas=report)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("games", "bridge", "out"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("ed", choices=["Normal", "Hard"])
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    with TemporaryDirectory() as td:
        result = reopen(core, args.games.resolve(), args.ed, Path(td))
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / f"retomadas-{args.ed}.json").write_text(json.dumps(result, indent=2) + "\n")
