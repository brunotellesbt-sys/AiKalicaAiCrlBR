"""Show two real interactions per edition in mGBA, using a disposable starting point."""

import ctypes
from pathlib import Path
from runpy import run_path
import struct
import sys
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/hoenn"))
native = run_path(str(ROOT / "Aqui/provas-ia2-gen1-4/ciclismo/moradias.py"))


def check(bridge, edition, output):
    folder = output / edition
    folder.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    core.read32.restype = ctypes.c_uint32
    seed = folder / "start.sav"
    with ZipFile(ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip") as z:
        seed.write_bytes(z.read(edition + "/2/RED/jogo.sav"))
    rom = ROOT / f"roms/Pokemon-Journey-Gen1-4-{edition}.gba"
    data = rom.read_bytes()
    game = native["FireRun"](core, rom, seed, folder, 0x081A7A31)

    def flag(n, enabled):
        at = core.read32(native["SAVE1"]) + 0x1E30 + n // 8
        mask = 1 << (n % 8)
        core.write8(at, (core.read8(at) & ~mask) | (mask if enabled else 0))

    def talk(room, x, y, label):
        game.warp(room, x, y)
        game.press(64, 2, 19)
        game.press(1, 2, 110)
        assert not game.unlocked()
        Image.frombytes(
            "RGBA", (240, 160), ctypes.string_at(core.image(), 240 * 160 * 4)
        ).convert("RGB").save(folder / (label + ".png"))
        for _ in range(40):
            game.press(1 if label == "family" else 2, 2, 65)
            if game.unlocked():
                return
        raise AssertionError(label)

    try:
        normal = edition == "Normal"
        for i, n in enumerate((0xB5D, 0xB5E, 0xB5F, 0x1AB0, 0x1AB1, 0x1040)):
            flag(n, i < 5 or not normal)
        if normal:
            talk((10, 1), 2, 6, "mauville")
        else:
            talk((41, 6), 9, 5, "cerulean")
        home = 1 if normal else 17
        _, room, _, _, _, second, third = struct.unpack_from(
            "<4H3Bx", data, native["FAMILY_HOMES"] + 12 * (home - 1)
        )
        pointer = native["pointer"]
        events = pointer(data, native["map_header"](data, room) + 4)
        objects = pointer(data, events + 4)
        owner = (
            (2 if second == 2 else 3 if third == 2 else data[events]) if normal else 1
        )
        x, y = struct.unpack_from("<hh", data, objects + 24 * (owner - 1) + 4)
        base = core.read32(native["SAVE1"])
        for n, value in [(0x40FB, 0), (0x40F7, home), (0x40FD, int(normal))]:
            core.write16(base + 0x2198 + 2 * (n - 0x4000), value)
        flag(0xB56, False)
        talk(divmod(room, 256), x, y + 1, "family")
    finally:
        core.stop()


if __name__ == "__main__":
    check(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
