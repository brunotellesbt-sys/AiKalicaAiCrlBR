"""Validate the BPS, movement logs and native frames for both editions."""

import argparse
import json
import struct
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageChops

# isort: off
from circuito import audit
from fachadas import HERE, HOOK, STUB, apply, caves, mountain, terrain
from cavernas import known_resume
# isort: on


def read(path):
    return json.loads(path.read_text())


def digest(data):
    return sha256(data).hexdigest()


def negative(before, after, room, n):
    # An intact door and traversable circuit alone should never approve a
    # square upper corner or a diagonal hole in the sand. Corrupt both sides.
    w, _, grid, offset, _ = terrain(after, room)
    top = min(y for _, y in mountain(grid))
    row = sorted(x for x, y in mountain(grid) if y == top)
    count = 0
    for x, sign in [(row[0], -1), (row[-1], 1)]:
        for a, b, tile in [(x, top, 0x471), (x + sign, top - 1, 0x112B)]:
            damaged = bytearray(after)
            struct.pack_into("<H", damaged, offset + 2 * (w * b + a), tile)
            try:
                audit(before, damaged, room, n)
            except AssertionError:
                count += 1
            else:
                raise AssertionError((room, a, b, tile))
    return count


def verify(args, ed, shapes, panoramas):
    root = args.frames / ed
    meta = read(HERE / "manifest.json")[ed]
    base = (args.base / (ed + ".gba")).read_bytes()
    bps = (HERE / (ed + ".bps")).read_bytes()
    assert digest(base) == meta["parent_sha256"]
    assert digest(bps) == meta["bps_sha256"]
    data = apply(bps, base)
    assert digest(data) == meta["rom_sha256"]
    assert data == (args.candidate / (ed + ".gba")).read_bytes()
    assert known_resume(base) and known_resume(data)
    mask = bytearray(data)
    for addr in (HOOK, STUB):
        mask[addr] ^= 1
        assert not known_resume(mask)
        mask[addr] ^= 1
    for start, length in [(HOOK, 4), (STUB, 128)]:
        mask[start : start + length] = base[start : start + length]
    records = []
    untouched_pixels = 0
    for n, room in sorted(caves().items()):
        name = f"{n:02}-"
        route = read(root / (name + "trajeto.json"))
        save = read(root / (name + "save.json"))
        sea = read(root / (name + "mar.json"))
        w, h, blocks, offset, door = terrain(data, room)
        old = terrain(base, room)[2]
        assert route["map"] == save["map"] == sea["map"] == list(room)
        assert route["door"] == list(door) and route["island"] == n
        assert route["inside"] == [door[5], door[4]]
        assert route["rom_sha256"] == meta["rom_sha256"]
        assert route["connected_sand"] == audit(base, data, room, n)
        assert save["checked_tiles_per_boot"] == sea["checked_tiles"] == w * h
        assert blocks[tuple(sea["surf"])] == 0x112B
        assert save["unpatched_cache"] == (0x499 if n == 13 else None)
        changed = [p for p in blocks if blocks[p] != old[p]]
        assert len(changed) == meta["islands"][str(n)]["changed"]
        for x, y in changed:
            assert min(x, y, w - 1 - x, h - 1 - y) >= 8
            i = offset + 2 * (w * y + x)
            mask[i : i + 2] = base[i : i + 2]
        for label in (
            "frente",
            "noroeste",
            "norte",
            "nordeste",
            "dentro",
            "surf",
            "antes-continue",
            "continue",
            "nova",
            "mar",
            "desembarque",
        ):
            with Image.open(root / (name + label + ".png")) as im:
                assert im.size == (240, 160)
                im.verify()
        with (
            Image.open(args.frames / "Normal" / (name + "antes.png")) as previous,
            Image.open(root / (name + "depois.png")) as im,
        ):
            assert previous.size == im.size == (16 * w, 16 * h)
            delta = ImageChops.difference(previous, im)
            for x, y in changed:
                delta.paste((0, 0, 0), (16 * x, 16 * y, 16 * (x + 1), 16 * (y + 1)))
            assert delta.getbbox() is None, (n, delta.getbbox())
            untouched_pixels += (w * h - len(changed)) * 256
            image_hash = digest(im.tobytes())
            assert panoramas.setdefault(n, image_hash) == image_hash
            rock = mountain(blocks)
            xx, yy = zip(*rock)
            box = (min(xx) * 16, min(yy) * 16, (max(xx) + 1) * 16, (max(yy) + 1) * 16)
            face_hash = digest(im.crop(box).tobytes())
            assert shapes.setdefault(len(rock), face_hash) == face_hash
        records.append(
            {
                "route": route,
                "save": save,
                "surf_save": sea,
                "panorama_rgb": image_hash,
                "rejected": negative(base, data, room, n),
            }
        )
    assert mask == base and set(shapes) == {46, 65, 81}
    trial = read(root / "piloto/resultado.json")
    coast = read(root / "piloto/cameras.json")
    assert trial["base_sha256"] == meta["rom_sha256"]
    assert trial["private_sha256"] == coast["rom_sha256"]
    assert len(coast["phases"]) == 8 and len(trial["legacy"]) == 3
    assert [r["area_dex"] for r in trial["paths"]] == [491, 488, 492]
    totals = {
        "islands": len(records),
        "unchanged_pixels": untouched_pixels,
        "steps": sum(r["route"]["steps"] for r in records),
        "rejected": sum(r["rejected"] for r in records),
        "freed": sum(m["new_sand"] for m in meta["islands"].values()),
        "cells_per_load": sum(r["save"]["checked_tiles_per_boot"] for r in records),
    }
    print(ed, totals)
    return {
        "edition": ed,
        "rom_sha256": meta["rom_sha256"],
        "pilot_sha256": trial["private_sha256"],
        "totals": totals,
        "faces_rgb": shapes,
        "cases": records,
    }


def panels(root, out):
    # Only crop, join and enlarge emulator pixels by an integer factor.
    def tile(name, rows, scale):
        w, h = rows[0][0].size
        panel = Image.new(
            "RGB", ((w + 4) * len(rows[0]) - 4, (h + 4) * len(rows) - 4), "#191827"
        )
        for j, row in enumerate(rows):
            for i, im in enumerate(row):
                assert im.size == (w, h)
                panel.paste(im, (i * (w + 4), j * (h + 4)))
        panel.resize(
            (panel.width * scale, panel.height * scale), Image.Resampling.NEAREST
        ).save(out / name)

    def shot(stem):
        return Image.open(root / (stem + ".png")).convert("RGB")

    old = (
        Path(__file__).resolve().parents[1] / "lavender/piloto/prototipo-descartado.png"
    )
    tile(
        "moon-dream.png",
        [
            [Image.open(old).convert("RGB"), shot("piloto/frente")],
            [shot("piloto/noroeste"), shot("piloto/nordeste")],
        ],
        2,
    )

    tile(
        "antes-depois.png",
        [
            [
                shot(f"{n:02}-{stage}").crop((x - 128, 96, x + 128, 320))
                for stage in ("antes", "depois")
            ]
            for n, x in [(13, 328), (0, 264)]
        ],
        2,
    )
    tile(
        "lateral.png",
        [[shot("01-" + s).crop((280, 160, 376, 304)) for s in ("antes", "depois")]],
        4,
    )
    tile(
        "cantos.png",
        [
            [shot("13-noroeste"), shot("13-nordeste")],
            [shot("cache-antigo"), shot("13-continue")],
        ],
        2,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "candidate", "frames", "out"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    shapes, panoramas = {}, {}
    a.out.mkdir(parents=True, exist_ok=True)
    for ed in ("Normal", "Hard"):
        record = verify(a, ed, shapes, panoramas)
        (a.out / (ed + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    panels(a.frames / "Normal", a.out)
    with ZipFile(a.out / "provas.zip", "w") as archive:
        for path in sorted(a.frames.rglob("*")):
            if path.is_file():
                assert path.suffix in (".json", ".png") and not path.stem.endswith(
                    (
                        "error",
                        "falha",
                    )
                )
                arc = ZipInfo(path.relative_to(a.frames).as_posix())
                archive.writestr(arc, path.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
