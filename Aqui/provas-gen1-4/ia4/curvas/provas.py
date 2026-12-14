"""Package the mGBA run and independently compare north-shore pixels."""

import argparse
import json
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[3] / "mods/hoenn/gen1-4-curvas-praia"
EDITIONS = ("Normal", "Hard")
CHANGED = (*range(8), 14)
HALLS = (*range(10), 11, 13, 15, 17)
PACK = HERE / "mgba.zip"


def pack(folder):
    with ZipFile(PACK, "w") as archive:
        for ed in EDITIONS:
            for group, prefix in (("final", ed), ("telas", ed + "/mapas")):
                root = folder / group / ed
                for path in sorted(root.rglob("*")):
                    if path.suffix not in {".png", ".json"}:
                        continue
                    name = f"{prefix}/{path.relative_to(root).as_posix()}"
                    archive.writestr(ZipInfo(name), path.read_bytes(), ZIP_DEFLATED)


def picture(archive, name):
    with Image.open(BytesIO(archive.read(name))) as img:
        return img.convert("RGB")


def check_maps(archive, changes):
    for n in (*CHANGED, 13):
        path = f"mapas/{n:02}"
        old = picture(archive, f"Normal/{path}-antes.png")
        new = picture(archive, f"Normal/{path}-depois.png")
        hard = picture(archive, f"Hard/{path}-depois.png")
        assert old.size == new.size == hard.size
        assert not ImageChops.difference(new, hard).getbbox(), n
        pixels = ImageChops.difference(old, new).load()
        touched = {
            (x // 16, y // 16)
            for y in range(new.height)
            for x in range(new.width)
            if any(pixels[x, y])
        }
        assert touched == changes.get(n, set()), (n, touched)


def verify(archive, ed, record):
    def read(name):
        return json.loads(archive.read(f"{ed}/{name}.json"))

    sha = record["rom_sha256"]
    islands = {}
    for n in range(18):
        route = read(f"{n:02}-trajeto")
        save, sea = read(f"{n:02}-save"), read(f"{n:02}-mar")
        assert route["rom_sha256"] == sha and route["island"] == n
        assert route["map"] == save["map"] == sea["map"]
        assert route["inside"] == route["door"][-2:][::-1]
        assert save["checked_tiles_per_boot"] == sea["checked_tiles"] > 0
        islands[tuple(route["map"])] = n
        for suffix in (
            "norte",
            "noroeste",
            "nordeste",
            "frente",
            "dentro",
            "surf",
            "continue",
            "mar",
        ):
            assert archive.getinfo(f"{ed}/{n:02}-{suffix}.png").file_size > 0
    assert len(islands) == 18 and islands[92, 36] == 13
    assert read("13-trajeto")["connected_sand"] == 222
    data = read("curvas/resultados")
    assert data["parent"] == record["parent_sha256"] and data["rom_sha256"] == sha
    assert (
        len(data["connections"]) == 11 and sum(c[4] for c in data["connections"]) == 3
    )
    changes = defaultdict(set)
    for room, points, before, after in data["corners"]:
        assert len(points) == 3 and len(before) == len(after) == 64
        changes[islands[tuple(room)]].update(map(tuple, points))
    assert set(changes) == set(CHANGED) and all(len(p) == 6 for p in changes.values())
    halls = [read(f"rotas/{n:02}") for n in HALLS]
    rooms = [b["room"] for h in halls for b in h["branches"]]
    assert sorted(rooms) == [[97, n] for n in range(41)]
    campaign = read("campanha/resultado")
    assert campaign["rom_sha256"] == sha and campaign["edition"] == ed
    assert sorted(campaign["locked"]) == ["488", "491", "492"]
    assert sorted(s["dex"] for s in campaign["legacy"]) == [488, 491, 492]
    paths = campaign["paths"]
    assert [[c["dex"] for c in p["captures"]] for p in paths] == [
        [488, 491],
        [491, 488],
        [492],
    ]
    assert [p["area"] for p in paths] == [[182, 72], [182, 72], [68, 14]]
    return dict(changes)


def previews(archive, write):
    # Each row shows NW then NE on Cave00. Integer enlargement only.
    corners = Image.new("RGB", (162, 130), "#eeeeee")
    for row, version in enumerate(("antes", "depois")):
        source = picture(archive, f"Normal/mapas/00-{version}.png")
        for column, x in enumerate((5, 21)):
            region = source.crop((16 * x, 144, 16 * x + 80, 208))
            corners.paste(region, (82 * column, 66 * row))
    corners = corners.resize((810, 650), Image.Resampling.NEAREST)
    island = picture(archive, "Normal/mapas/13-depois.png")
    for name, preview in [("curvas.png", corners), ("moon-dream.png", island)]:
        if write:
            preview.save(HERE / name)
        with Image.open(HERE / name) as reference:
            assert preview.size == reference.size
            assert not ImageChops.difference(
                preview, reference.convert("RGB")
            ).getbbox()


def main():
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path)
    args = parser.parse_args()
    if args.pack:
        pack(args.pack)
    manifest = json.loads((MOD / "manifest.json").read_bytes())
    with ZipFile(PACK) as archive:
        assert archive.testzip() is None
        results = [verify(archive, ed, manifest[ed]) for ed in EDITIONS]
        assert results[0] == results[1]
        check_maps(archive, results[0])
        previews(archive, args.pack)
        print(
            "Normal e Hard · 54 peças, 18 praias, 11 divisas, 14 vestíbulos e 41 salas"
        )
        print(len(archive.namelist()), "arquivos conferidos")


if __name__ == "__main__":
    main()
