"""Verify the preserved replay against the actual #220 saves, without a cartridge."""

import argparse
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image
from transferir import BEACH, HERE, TERRAIN_SHA

# isort: split
from cavernas import MODS, NEW_MARKERS, ROOT
from margem import EAST, ZOOM, coast, east
from partidas import FLAGS, POSITIONS, inputs, latest_save_block

LUA = ROOT / "Aqui/provas-gen1-4/ia3/lua"
EDITIONS = ("Normal", "Hard")
CANDIDATES = {
    "Normal": "2c6da8fdd22f6ef810f40c1fe11c5520f4985e326ec4df14cbb5f9504700b125",
    "Hard": "96be9e3d91d63db50cce1595fcf30f6e1ab9c6ef88d1f5cc879d80be650d67d1",
}


def check(archive, proof, pairs):
    terrain = proof.read("praia.bin")
    assert sha256(terrain).hexdigest() == TERRAIN_SHA
    art = east(coast(proof)[1], terrain)
    manifest = json.loads((MODS / "gen1-4-escadas-ligas/manifest.json").read_bytes())
    for ed in EDITIONS:
        run = json.loads(archive.read(f"{ed}/resultado.json"))
        r = json.loads(archive.read(f"{ed}/transferencia.json"))
        assert run["edition"] == ed and tuple(r["beach"]) == BEACH
        assert r["parent"] == manifest[ed]["rom_sha256"] == run["base_sha256"]
        assert r["candidate"] == run["private_sha256"] == CANDIDATES[ed]
        assert r["chart"] == {k: sha256(v).hexdigest() for k, v in art.items()}
        assert r["cameras"]["positions"] == 120 and len(r["cameras"]["phases"]) == 8
        assert len(r["saves"]) == 29
        for label, raw, room, xy, version in inputs(ed, proof, pairs):
            record = r["saves"][label]
            assert record["input_sha256"] == sha256(raw).hexdigest()
            assert (
                record["flags_sha256"]
                == sha256(latest_save_block(raw)[FLAGS]).hexdigest()
            )
            assert record["version"] == version
            assert (tuple(record["room"]), tuple(record["position"])) == (room, xy)
            assert record["returned"] == [
                list(room),
                [34, 20] if label in POSITIONS else list(xy),
            ]
        assert run["surf_saves"]["lap"]["steps"] == 46
        assert run["cerulean"]["restored_cells"] == 920
        assert [p["area"] for p in run["paths"]] == [[99, 32], [99, 32], [182, 72]]
        assert [[c["dex"] for c in p["captures"]] for p in run["paths"]] == [
            [488, 491],
            [491, 488],
            [492],
        ]
        assert {c["dex"] for c in run["legacy"]} == set(NEW_MARKERS)
        for c in run["legacy"]:
            assert c["exterior"] == ([20, 18] if c["dex"] == 492 else [34, 20])
        for dex, xy in NEW_MARKERS.items():
            for scale, cells in [(1, EAST), (2, ZOOM)]:
                label = f"{dex}-{scale}x"
                x, y, left, top, u, v = r["area_views"][label]
                assert (x, y) == xy
                assert (u, v) == (8 + (x - left) * scale, 24 + (y - top) * scale)
                for tag in ("marca", "fundo"):
                    frame = Image.open(BytesIO(archive.read(f"{ed}/{label}-{tag}.png")))
                    assert (frame.getpixel((u, v)) == (255, 214, 33)) == (
                        tag == "marca"
                    )
                    if tag == "fundo" and dex != 492:
                        for a, b in cells:
                            pixel = 8 + a - left * scale, 24 + b - top * scale
                            assert frame.getpixel(pixel) == (24, 115, 0)
        print(ed, r["candidate"], "OK")
    assert archive.read("Normal/mapa.png") == archive.read("Hard/mapa.png")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pack", type=Path, help="fresh output from ensaio.py")
    p.add_argument("--archive", type=Path, default=HERE / "provas.zip")
    args = p.parse_args()
    if args.pack:
        with ZipFile(args.archive, "x") as archive:
            for ed in EDITIONS:
                for path in sorted((args.pack / ed).iterdir()):
                    if path.suffix == ".png" or path.name in (
                        "resultado.json",
                        "transferencia.json",
                    ):
                        archive.writestr(
                            ZipInfo(f"{ed}/{path.name}"),
                            path.read_bytes(),
                            ZIP_DEFLATED,
                        )
    with (
        ZipFile(args.archive) as archive,
        ZipFile(LUA / "provas.zip") as proof,
        ZipFile(LUA / "compatibilidade.zip") as pairs,
    ):
        check(archive, proof, pairs)


if __name__ == "__main__":
    main()
