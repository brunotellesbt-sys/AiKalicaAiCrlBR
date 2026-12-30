"""Vincular os passos das duas edições a cada direção da planilha anterior."""

import itertools
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from campo import HERE, ROOT, Atlas, lines
from hoenn import routes
from PIL import Image
from vistas import extra, small


def pack(root):
    with TemporaryDirectory(dir=HERE) as tmp:
        dest = Path(tmp)
        collect(root, dest)
        for f in dest.iterdir():
            f.replace(HERE / f.name)


def collect(root, dest):
    manifest = json.loads(
        (ROOT / "mods/hoenn/gen1-4-coast04/manifest.json").read_bytes()
    )
    game = Atlas(ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba")
    for test in json.loads(
        (ROOT / "mods/hoenn/atlas-route-pruning/evidence/navigation.json").read_bytes()
    )["reef_bumps"]:
        name, x, y = test["blocked"]
        assert game.grid(name.removeprefix("JourneyAtlas"))[y][x] & 0xC00
    expected = {
        "atlas": game.tests(),
        "quinas": game.corners(),
        "limites": game.walls(),
        "praias": game.landings(),
        "hoenn": routes(game),
        "vistas": extra(game),
        "curtos": small(),
    }
    cases = {suite: dict(trips) for suite, trips in expected.items()}
    paths = {}
    for ed in ("Normal", "Hard"):
        source = root / ed
        log = {}
        counts = Counter()
        seed = (
            HERE.parent
            / f"provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
        )
        digest_seed = sha256(seed.read_bytes()).hexdigest()
        with ZipFile(dest / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
            for suite, group in {
                **cases,
                "ever": {"antes": None, "depois": None},
            }.items():
                for name, steps in group.items():
                    path = Path(suite) / (name + ".json")
                    record = json.loads((source / path).read_bytes())
                    version = (
                        "parent_sha256"
                        if str(path) == "ever/antes.json"
                        else "rom_sha256"
                    )
                    assert record["rom"] == manifest[ed][version], path
                    if suite != "ever":
                        assert record["bateria"] == digest_seed, path
                    moves = record["passos"]
                    log[str(path)] = moves
                    if steps:
                        for want, actual in zip(steps, moves, strict=True):
                            n, x, y, action, *mode = want
                            assert actual[:-1] == [
                                action,
                                n,
                                *game.ids[n],
                                x,
                                y,
                                mode[0] if mode else True,
                            ], path
                    for r in moves:
                        if r[-1]:
                            photo = Path(suite) / (r[-1] + ".png")
                            with Image.open(source / photo) as im:
                                assert im.size == (240, 160)
                                im.verify()
                            z.write(source / photo, photo)
                            counts[suite] += 1
                    for sav, digest in record.get("baterias", {}).items():
                        file = Path(suite) / sav
                        assert (
                            sha256((source / file).read_bytes()).hexdigest() == digest
                        )
                        z.write(source / file, file)
                    z.write(source / path, path)
        if ed == "Normal":
            paths = log
        else:
            assert paths == log
        print(ed, dict(counts), sum(counts.values()))
    controls = {}
    for path, steps in paths.items():
        for src, dst in itertools.pairwise(steps):
            if dst[0] in "NSLO" and src[1] != dst[1]:
                controls[src[1], dst[0], dst[1]] = (
                    path,
                    f"{src[4]},{src[5]}→{dst[4]},{dst[5]}",
                )
    table = ["Origem\tRumo\tDestino\tÁgua livre na altura 1\tProva\tPosição"]
    for a, d, b, o, e, p, r, s, t in lines:
        if not a.startswith(("Scene", "Sea")):
            continue
        cells = list(game.contact(a, d, b, o))
        assert len(cells) == e
        openings = sum(i & 0xFC00 == j & 0xFC00 == 0x1000 for _, i, j in cells)
        assert openings == p
        if openings:
            proof, position = controls[a, d, b]
        else:
            proof = f"limites/{a}-{d}-{b}.json"
            start = paths[proof][0]
            position = f"{start[4]},{start[5]}"
        table.append(f"{a}\t{d}\t{b}\t{openings}\t{proof}\t{position}")
    assert len(table) == 1288
    (dest / "divisas.tsv").write_text("\n".join(table) + "\n")
    print("Casos", {n: len(p) for n, p in cases.items()})


if __name__ == "__main__":
    pack(Path(sys.argv[1]))
