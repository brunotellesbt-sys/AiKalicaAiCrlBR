"""Compare the foggy gym in both ROMs and load old in-gym batteries."""

import hashlib
import json
import math
import tempfile
from pathlib import Path

from percorrer import capture, place_outside
from PIL import Image, ImageStat
from revisao import MANIFEST, ROOT, Run, options

ROOMS = [(4, 1), (4, 2)]


def panorama(run, room):
    sheet = Image.new("RGB", (17 * 16, 19 * 16))
    for y in range(0, 19, 8):
        for x in range(0, 17, 12):
            u, v = min(x + 6, 16), min(y + 4, 18)
            place_outside(run, room, u, v)
            run.c.frames(70, 0)
            left, top = 112 + 16 * (x - u), 72 + 16 * (y - v)
            chunk = capture(run.c).crop((left, top, left + 192, top + 128))
            # Replace the player with the same tiles from a second native view.
            place_outside(run, room, u - 3, v)
            run.c.frames(70, 0)
            chunk.paste(
                capture(run.c).crop((152, 48, 184, 104)), (104 - left, 48 - top)
            )
            sheet.paste(chunk, (16 * x, 16 * y))
    return sheet


def measure(run, out, label):
    place_outside(run, ROOMS[0], 13, 10)
    assert 1 in run.visible()
    samples = []
    frames = Image.new("RGB", (720, 320))
    for i in range(6):
        run.c.frames(45, 0)
        img = capture(run.c)
        frames.paste(img, ((i % 3) * 240, (i // 3) * 160))
        edge, floor = [
            ImageStat.Stat(img.crop((87, y, 105, y + 1))).mean for y in (87, 88)
        ]
        samples.append(round(math.dist(edge, floor), 2))
    frames.save(out / (label + "-vapor.png"))
    for room in ROOMS:
        panorama(run, room).save(out / f"{label}-{room[1]}.png")
    return samples


def migration(args, core, out, tmp, room, point):
    old = tmp / "old.sav"
    run = Run(core, args.parent.resolve(), args.save, tmp, 0x081A7A31)
    try:
        place_outside(run, room, *point)
        run.save_continue(old)
        objects = run.visible()
    finally:
        core.stop()
    run = Run(core, args.rom.resolve(), old, tmp, 0x081A7A31)
    try:
        assert run.unlocked() and run.visible() == objects
        assert (run.location(), run.position()) == (room, point)
        capture(core).save(out / f"legado-{room[1]}.png")
        run.walk("right", 1)
        run.walk("left", 1)
        run.save_continue(tmp / "current.sav")
        assert run.unlocked() and (run.location(), run.position()) == (room, point)
        return {
            "room": room,
            "point": point,
            "objects": sorted(objects),
            "walk_and_resave": True,
        }
    finally:
        core.stop()


def main():
    from build_gen1_4_good_rod import apply

    args, core, data = options(compare=True)
    out = args.output / "lavaridge"
    out.mkdir(exist_ok=True)
    release = MANIFEST[args.edition]
    birth = args.parent.read_bytes()
    assert hashlib.sha256(birth).hexdigest() == release["birth"]
    delta = ROOT / "mods/hoenn/gen1-4-eon-ticket" / (args.edition + "-apos-191.bps")
    parent = apply(delta.read_bytes(), birth)
    assert hashlib.sha256(parent).hexdigest() == release["parent"]
    assert len(data) == len(parent)
    changes = [i for i, (a, b) in enumerate(zip(parent, data)) if a != b]
    banks = [
        i
        for i in changes
        if 0x11CCEE4 + 6 * 32 <= i < 0x11CCEE4 + 9 * 32 and (i - 0x11CCEE4) % 32 >= 2
    ]
    high = [
        i
        for i in changes
        if 0x1122A90 <= i < 0x1122A90 + 0x3D * 16 and data[i] ^ parent[i] == 0xE0
    ]
    assert len(banks) == 51 and sorted(high + banks) == changes
    assert high == [
        0x1122A90 + 16 * (start + x) + 2 * tile + 1
        for start in (0x18, 0x20)
        for x in range(5)
        for tile in range(4, 8)
    ]
    results = {
        "edition": args.edition,
        "hashes": release,
        "changed_palette_bytes": len(banks),
        "changed_tile_attributes": len(high),
    }
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for rom, label in [(args.parent, "antes"), (args.rom, "depois")]:
            run = Run(core, rom.resolve(), args.save, tmp, 0x081A7A31)
            try:
                results[label] = measure(run, out, label)
            finally:
                core.stop()
        assert all(new > old for old, new in zip(results["antes"], results["depois"]))
        results["migration"] = [
            migration(args, core, out, tmp, room, point)
            for room, point in zip(ROOMS, [(13, 10), (3, 3)])
        ]
    (out / "comparacao.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
