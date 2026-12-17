"""Assist only the new map, separate from all controller runs."""

import ctypes
import json
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "Aqui/provas-ia2-gen1-4/alerta-234"))
from panorama import play, panorama


def main(bridge, folder, output):
    core = ctypes.CDLL(bridge)
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    for ed, row in json.loads(
        (Path(__file__).resolve().parent / "prototipo/manifest.json").read_bytes()
    ).items():
        save = (
            ROOT
            / "Aqui/provas-ia2-gen1-4/24-insignias"
            / f"{ed.lower()}-24-insignias.sav"
        )
        rom = Path(folder) / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        assert sha256(rom.read_bytes()).hexdigest() == row["rom_sha256"]
        with (
            tempfile.TemporaryDirectory() as tmp,
            play(core, rom.resolve(), save, Path(tmp)) as game,
        ):
            game.c.frames(32, 0)
            panorama(game, (96, 7), 22, 31, save).save(Path(output) / f"{ed}.png")


if __name__ == "__main__":
    main(*sys.argv[1:])
