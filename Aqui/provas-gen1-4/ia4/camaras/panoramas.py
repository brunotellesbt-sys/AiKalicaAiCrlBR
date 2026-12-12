"""Stitch native mGBA views of the four interiors with the player out of the way."""

import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from PIL import Image

from interiores_teste import HALL, SAVE_FLAGS
from testar import ChamberMaps, FIELD, PACKAGE, ROOT, Run, place, rows, screen


def panorama(run, cart, name):
    room = cart.map_ids[cart.symbols[name]]
    width, height, _ = cart.terrain(name)
    sheet = Image.new("RGB", (width * 16, height * 16))
    for y in range(0, height, 8):
        for x in range(0, width, 12):
            cx = min(x + 6, width - 1)
            cy = min(y + 4, height - 1)
            place(run, room, (cx, cy))
            run.c.frames(70, 0)
            left = 112 + 16 * (x - cx)
            top = 72 + 16 * (y - cy)
            chunk = screen(run.c).crop((left, top, left + 192, top + 128))
            # A view three tiles to the left supplies the pixels obscured by the player.
            place(run, room, (cx - 3, cy))
            run.c.frames(70, 0)
            chunk.paste(screen(run.c).crop((152, 48, 184, 104)), (104 - left, 48 - top))
            sheet.paste(chunk, (16 * x, 16 * y))
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=["Normal", "Hard"])
    for name in ("rom", "bridge", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    release = json.loads((PACKAGE / "interiores.json").read_text())[args.edition]
    data = args.rom.read_bytes()
    assert sha256(data).hexdigest() == release["rom_sha256"]
    chambers = [r for r in rows() if r["national_dex"] in SAVE_FLAGS]
    cart = ChamberMaps(data, chambers)
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    battery = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (args.edition.lower() + "-24-insignias.sav")
    )
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        run = Run(core, args.rom.resolve(), battery, Path(td), FIELD)
        try:
            for room in [*(r["room"] for r in chambers), HALL["room"]]:
                panorama(run, cart, room).save(args.out / f"{room}-mapa.png")
        finally:
            core.stop()


if __name__ == "__main__":
    main()
