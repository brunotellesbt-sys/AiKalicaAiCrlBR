"""Repetir na ROM final os casos em que a câmera mudou na segunda montagem."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from campo import HERE, ROOT, Atlas, Field

MOD = ROOT / "mods/hoenn/gen1-4-curvas-surf"


PENDING = {
    f"atlas/{key}.json"
    for key in (
        "Sea000-S-Coast07",
        "Sea040-S-Coast23",
        "Sea472-S-Coast28",
        "Sea495-S-Coast01",
    )
}


def cases(z, atlas):
    keys = {k for k, _ in run_path(str(MOD / "montar.py"))["views"](atlas.g)}
    keys.update([(0, 6), (0, 42), (93, 30), (0, 8), (94, 4), (94, 17)])
    for path in z.namelist():
        if path.endswith(".json") and not path.startswith("ever/"):
            steps = json.loads(z.read(path))["passos"]
            if path in PENDING or any(tuple(s[2:4]) in keys for s in steps):
                yield path, steps

    for x in (68, 72, 79):
        steps = []
        route = [("MossdeepCity", 38, "inicio"), ("MossdeepCity", 39, "S")]
        if x == 68:
            assert atlas.grid("Route127")[0][x] == 0x1170
            route.extend(
                [
                    ("Route127", 0, "S"),
                    ("Route127", 1, "S"),
                    ("Route127", 0, "N"),
                    ("MossdeepCity", 39, "N"),
                ]
            )
        else:
            assert atlas.grid("Route127")[0][x] & 0xC00
            route.append(("MossdeepCity", 39, "S"))
        route.append(("MossdeepCity", 38, "N"))
        for i, (n, y, d) in enumerate(route):
            steps.append([d, n, *atlas.ids[n], x, y, True, f"face-{x}-{i}"])
        yield f"morro/face-{x}.json", steps


def replay(lib, ed, out, roms=ROOT / "roms"):
    rom = roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    seed = HERE.parent / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    atlas = Atlas(rom)
    folder = out / ed
    folder.mkdir(exist_ok=True, parents=True)
    digest = sha256(atlas.g.data).hexdigest()
    with TemporaryDirectory() as tmp, ZipFile(HERE / f"{ed}.zip") as z:
        f = Field(lib, rom, seed, Path(tmp), folder, atlas)
        try:
            for path, steps in cases(z, atlas):
                target = folder / path
                if target.exists() and json.loads(target.read_bytes())["rom"] == digest:
                    continue
                f.folder = target.parent
                f.folder.mkdir(exist_ok=True)
                print(ed, path, flush=True)
                result = []
                for action, n, _, _, x, y, surf, title in steps:
                    result.append(f.check(action, n, x, y, surf, title))
                assert steps == result
                target.write_text(
                    json.dumps(
                        {
                            "rom": digest,
                            "bateria": sha256(seed.read_bytes()).hexdigest(),
                            "passos": result,
                        }
                    )
                )
        finally:
            f.c.stop()


def audit(z, ed, atlas):
    manifest = json.loads((MOD / "manifest.json").read_bytes())[ed]
    with ZipFile(HERE / f"{ed}.zip") as original:
        expected = dict(cases(original, atlas))
    seed = HERE.parent / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    seed_hash = sha256(seed.read_bytes()).hexdigest()
    records = {}
    photos = set()
    assert len(expected) == 77
    for path in [*expected, "ever/antes.json", "ever/depois.json"]:
        rec = json.loads(z.read(path))
        key = "parent_sha256" if path == "ever/antes.json" else "rom_sha256"
        assert rec["rom"] == manifest[key], path
        steps = records[path] = rec["passos"]
        if path in expected:
            assert steps == expected[path] and rec["bateria"] == seed_hash, path
        elif key == "parent_sha256":
            assert [s[6] for s in steps] == [True, False, True, False]
        else:
            assert len(steps) == 130 and all(s[6] for s in steps)
            assert len({tuple(s[4:6]) for s in steps if s[1] == "Coast04"}) == 54
            assert (
                sha256(z.read("ever/quina.sav")).hexdigest()
                == rec["baterias"]["quina.sav"]
            )
        for row in steps:
            if row[-1]:
                item = str(Path(path).parent / (row[-1] + ".png"))
                assert z.read(item).startswith(b"\x89PNG\r\n\x1a\n")
                photos.add(item)
    assert len(photos) == 399
    assert set(z.namelist()) == photos | set(records) | {"ever/quina.sav"}
    assert z.testzip() is None
    return records


def pack(root):
    results = []
    with TemporaryDirectory(dir=HERE) as tmp:
        for ed in ("Normal", "Hard"):
            atlas = Atlas(ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba")
            dest = Path(tmp) / f"Curvas-{ed}.zip"
            with ZipFile(dest, "w", ZIP_DEFLATED) as z:
                for p in sorted((root / ed).rglob("*")):
                    if p.is_file():
                        z.write(p, p.relative_to(root / ed))
            with ZipFile(dest) as z:
                results.append(audit(z, ed, atlas))
        assert results[0] == results[1]
        for f in Path(tmp).iterdir():
            f.replace(HERE / f.name)


if __name__ == "__main__":
    if sys.argv[1] == "pack":
        pack(Path(sys.argv[2]))
    else:
        replay(
            Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), *map(Path, sys.argv[4:])
        )
