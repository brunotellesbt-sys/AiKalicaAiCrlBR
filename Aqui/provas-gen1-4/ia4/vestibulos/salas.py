"""Compare native views, layouts and graphics of the 14 sanctuary halls."""

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [
    str(ROOT / "mods/hoenn/gen1-4-vestibulos"),
    str(Path(__file__).resolve().parents[1] / "fachadas"),
]
from vestibulos import HALLS, blocks, piece
from vistas import panorama, place, play, screen, settings


def compare(a, b, room):
    layout, old, bank = blocks(a, room)
    l, new, other = blocks(b, room)
    assert l == layout
    changed = set()
    for i, (x, y) in enumerate(zip(old, new, strict=True)):
        assert x >> 10 == y >> 10
        if x & 1023 < 512:
            assert x == y
            continue
        ob, oa = piece(a, bank, x)
        nb, na = piece(b, other, y)
        assert oa == na
        if ob != nb:
            changed.add((i % 22, i // 22))
    allowed = {
        (x, y)
        for x in range(22)
        for y in range(22)
        if x < 3 or x > 18 or y == 21 or (x == 14 and y in [18, 19])
    }
    assert changed <= allowed
    assert (14, 18) in changed and (14, 19) in changed
    return allowed


def main():
    a = settings()
    before, after = a.old.read_bytes(), a.rom.read_bytes()
    out = a.out / "salas"
    out.mkdir(exist_ok=True)
    stats = {}
    with tempfile.TemporaryDirectory() as td:
        for label, path in [("antes", a.old), ("depois", a.rom)]:
            with play(a.core, path, a.save, Path(td)) as run:
                for n in HALLS:
                    room = (83, n)
                    base = f"{n:02}-{label}"
                    img = panorama(run, room, 22, 22)
                    img.save(out / f"{base}.png")
                    for pos, side in [
                        ((13, 19), "saida"),
                        ((4, 5), "oeste"),
                        ((17, 15), "leste"),
                        ((11, 4), "norte"),
                    ]:
                        place(run, room, pos)
                        run.c.frames(170, 0)
                        screen(run.c).save(out / f"{base}-{side}.png")
                    if label == "antes":
                        continue
                    assert not any(
                        a.core.read8(0x6000000 + 32 * 0x239 + j) for j in range(64)
                    )
                    allowed = compare(before, after, n)
                    prev = Image.open(out / f"{n:02}-antes.png")
                    diff = ImageChops.difference(prev, img)
                    assert diff.getbbox()
                    for x, y in allowed:
                        diff.paste(
                            (0, 0, 0), (16 * x, 16 * y, 16 * x + 16, 16 * y + 16)
                        )
                    assert not diff.getbbox(), (n, diff.getbbox())
                    stats[n] = {
                        "tiles_checked": 484,
                        "unchanged_inner_pixels": (484 - len(allowed)) * 256,
                    }
                    print(a.ed, n, "ok", flush=True)
    (out / "resultado.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    main()
