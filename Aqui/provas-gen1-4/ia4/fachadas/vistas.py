"""Compare native Gen 1–4 island exteriors and stitch the full camera views."""

import argparse
import ctypes
import json
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [
    str(ROOT / "mods/hoenn/gen1-4-fachadas"),
    str(Path(__file__).resolve().parents[1] / "lavender/piloto"),
]
from fachadas import caves, terrain
from teste import place, play, screen


def settings():
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ed", choices=["Normal", "Hard"])
    for s in ("base", "candidate", "bridge", "out"):
        p.add_argument(s, type=Path)
    p.add_argument("--only", type=int, nargs="+")
    a = p.parse_args()
    a.old = (a.base / (a.ed + ".gba")).resolve()
    a.rom = (a.candidate / (a.ed + ".gba")).resolve()
    meta = json.loads((a.candidate / "manifest.json").read_text())[a.ed]
    assert sha256(a.old.read_bytes()).hexdigest() == meta["parent_sha256"]
    assert sha256(a.rom.read_bytes()).hexdigest() == meta["rom_sha256"]
    a.save = (
        ROOT
        / "Aqui/provas-ia2-gen1-4/24-insignias"
        / (a.ed.lower() + "-24-insignias.sav")
    )
    a.core = ctypes.CDLL(str(a.bridge.resolve()))
    a.core.image.restype = ctypes.c_void_p
    a.out = a.out / a.ed
    a.out.mkdir(parents=True, exist_ok=True)
    return a


def panorama(run, room, w, h):
    # Cover the exact map rectangle. Two native views of each slice avoid
    # obscuring the ground with the avatar. 384 frames keep the tide in phase.
    sheet = Image.new("RGB", (w * 16, h * 16))
    for y in range(0, h, 8):
        for x in range(0, w, 12):
            u, v = min(x + 6, w - 1), min(y + 4, h - 1)
            left, top = 112 + 16 * (x - u), 72 + 16 * (y - v)
            place(run, room, (u, v))
            run.c.frames(174, 0)
            frame = screen(run.c).crop((left, top, left + 192, top + 128))
            place(run, room, (u - 3, v))
            run.c.frames(174, 0)
            frame.paste(screen(run.c).crop((152, 48, 184, 104)), (104 - left, 48 - top))
            sheet.paste(frame, (x * 16, y * 16))
    return sheet


def main():
    args = settings()
    with tempfile.TemporaryDirectory() as td:
        for label, path in [("depois", args.rom), ("antes", args.old)]:
            # All changing terrain and both banks are identical in both editions.
            # Keep a complete before set from Normal and new maps from both games.
            if label == "antes" and args.ed == "Hard":
                continue
            data = path.read_bytes()
            with play(args.core, path, args.save, Path(td)) as run:
                run.c.frames(32, 0)
                for n, room in sorted(caves().items()):
                    if args.only and n not in args.only:
                        continue
                    w, h, *_ = terrain(data, room)
                    sheet = panorama(run, room, w, h)
                    sheet.save(args.out / f"{n:02}-{label}.png")
                    print(args.ed, n, label, flush=True)


if __name__ == "__main__":
    main()
