"""Continue com a bateria original do #264 em cada lado da saída sul."""

import ctypes
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from cameras import (
    FIELD,
    HERE,
    ROOT,
    Cameras,
    Campaign,
    Coast,
    badges,
    bridge,
    digest,
    members,
    slots,
)

CASES = {
    "oeste/107-00": (96, 8, 2, 30),
    "oeste/121-00": (92, 69, 3, 0),
    "volta/140-00": (92, 69, 4, 0),
    "volta/154-00": (96, 8, 2, 30),
}


def run(core, out):
    parent = json.loads((ROOT / "mods/hoenn/gen1-4-foz/manifest.json").read_bytes())
    current = json.loads(
        (ROOT / "mods/hoenn/gen1-4-camera-114/manifest.json").read_bytes()
    )
    with ZipFile(HERE / "antes.zip") as z, TemporaryDirectory() as tmp:
        for ed in ("Normal", "Hard"):
            rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba"
            data = rom.read_bytes()
            assert digest(data) == current[ed]["rom_sha256"]
            for case, pos in CASES.items():
                name = ed + "/" + case
                row = json.loads(z.read(name + "/registro.json"))
                assert row["rom"] == parent[ed]["rom_sha256"] and row["saves"]["local"][
                    :5
                ] == [*pos, 8]
                old = z.read("blobs/" + row["files"]["local.sav"])
                assert digest(old) == row["files"]["local.sav"]
                folder = out / name
                folder.mkdir(parents=True)
                save = Path(tmp) / "anterior.sav"
                save.write_bytes(old)
                game = Cameras(core, rom, save, Path(tmp), FIELD)
                try:
                    game.out, game.coast, game.table = (
                        folder,
                        Coast(data),
                        Campaign(rom).symbols(),
                    )
                    game.buttons, game.steps, game.track, game.views = [], [], [], []
                    game.files, game.phases, game.saves, game.atlas = {}, {}, {}, {}
                    game.observe(pos)
                    assert badges(game) == [255] * 3
                    team = members(core)
                    game.press(0, 1, 210)
                    game.snap("entrada")
                    game.resume("local")
                    game.press(0, 1, 210)
                    game.snap("retomada")
                    game.observe(pos)
                    assert team == members(core) and badges(game) == [255] * 3
                    assert (
                        slots((folder / "local.sav").read_bytes())[0] == slots(old)[1]
                    )
                    record = {
                        "rom": digest(data),
                        "seed": digest(old),
                        "team": team,
                        "badges": badges(game),
                        "inputs": game.buttons,
                        "track": game.track,
                        "views": game.views,
                        "files": game.files,
                        "saves": game.saves,
                    }
                    (folder / "registro.json").write_text(
                        json.dumps(record, indent=1) + "\n"
                    )
                    print(name, pos, flush=True)
                finally:
                    core.stop()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    core = bridge(Path(sys.argv[1]))
    core.read32.restype = ctypes.c_uint32
    run(core, Path(sys.argv[2]))
