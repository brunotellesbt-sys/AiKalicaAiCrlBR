"""Vincular os passos das duas edições a cada direção da planilha anterior."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from campo import Atlas, HERE, ROOT, lines
from PIL import Image
from hoenn import routes
from vistas import extra, small


def pack(root):
    game = Atlas(ROOT / "roms/Pokemon-Journey-Gen1-4-Normal.gba")
    for test in json.loads(
        (ROOT / "mods/hoenn/atlas-route-pruning/evidence/navigation.json").read_bytes()
    )["reef_bumps"]:
        name, x, y = test["blocked"]
        assert game.grid(name.removeprefix("JourneyAtlas"))[y][x] & 0xC00
    expected = {
        "atlas": game.tests(),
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
        with ZipFile(HERE / (ed + ".zip"), "w", ZIP_DEFLATED) as z:
            for suite, group in {
                **cases,
                "ever": {"antes": None, "depois": None},
            }.items():
                for name, steps in group.items():
                    path = Path(suite) / (name + ".json")
                    record = json.loads((source / path).read_bytes())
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
        for src, dst in zip(steps, steps[1:]):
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
        if a == "Sea412" and b == "Coast04":
            assert openings == 6 and p == 0
        else:
            assert openings == p
        if t != "—":
            proof, position = "#367", t
        elif openings:
            proof, position = controls[a, d, b]
        else:
            proof = f"limites/{a}-{d}-{b}.json"
            start = paths[proof][0]
            position = f"{start[4]},{start[5]}"
        table.append(f"{a}\t{d}\t{b}\t{openings}\t{proof}\t{position}")
    assert len(table) == 1288
    (HERE / "divisas.tsv").write_text("\n".join(table) + "\n")
    print("Casos", {n: len(p) for n, p in cases.items()})


if __name__ == "__main__":
    pack(Path(sys.argv[1]))
