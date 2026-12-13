"""Validate run coverage and collect only native screenshots and test records."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from conferir_bps import HALLS, HERE, read
from PIL import Image


def panel(folder, out, name, paths):
    images = [Image.open(folder / (p + ".png")).convert("RGB") for p in paths]
    assert all(i.size == (240, 160) for i in images)
    result = Image.new("RGB", (484, 164 * (len(images) // 2) - 4), "#18172b")
    for j, im in enumerate(images):
        result.paste(im, (244 * (j % 2), 164 * (j // 2)))
    result.resize((result.width * 2, result.height * 2), Image.Resampling.NEAREST).save(
        out / name
    )


def check(root, ed, reference):
    p = root / "provas" / ed
    outside = root / "exteriores" / ed
    sha = read(HERE / "manifest.json")[ed]["rom_sha256"]
    old = read(p / "cache.json")
    assert old["stale"] == 150 and old["checked"] == 484 and old["rom_sha256"] == sha
    trial = read(p / "lavender/resultado.json")
    campaign = read(p / "campanha/resultado.json")
    camera = read(p / "lavender/cameras.json")
    assert trial["base_sha256"] == campaign["rom_sha256"] == sha
    assert camera["rom_sha256"] == trial["private_sha256"]
    assert len(camera["phases"]) == 8 and camera["positions"] == 120
    for log in (trial, campaign):
        assert len(log["legacy"]) == 3
        assert [r["area_dex"] for r in log["paths"]] == [491, 488, 492]
    stats = read(p / "salas/resultado.json")
    targets = set()
    for n in HALLS:
        record = read(p / f"rotas/{n:02}.json")
        assert record["rom_sha256"] == sha and record["room"] == [83, n]
        assert stats[str(n)]["tiles_checked"] == 484
        assert record["old_sha256"] and record["save_sha256"]
        for row in record["branches"]:
            assert tuple(row["room"]) not in targets
            targets.add(tuple(row["room"]))
            assert (p / "rotas" / f"{row['slot']}-chegada.png").is_file()
        frame = (p / f"salas/{n:02}-depois.png").read_bytes()
        assert reference.setdefault(n, frame) == frame
    assert targets == {(97, n) for n in range(41)}
    for n in range(18):
        route = read(outside / f"{n:02}-trajeto.json")
        assert route["rom_sha256"] == sha and route["island"] == n
        water = read(outside / f"{n:02}-mar.json")
        dry = read(outside / f"{n:02}-save.json")
        assert water["map"] == dry["map"] == route["map"]
    print(
        ed,
        len(targets),
        "chambers",
        sum(r["unchanged_inner_pixels"] for r in stats.values()),
        "inner pixels",
    )


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    reference = {}
    for ed in ("Normal", "Hard"):
        check(args.root, ed, reference)
    args.out.mkdir(parents=True, exist_ok=True)
    p = args.root / "provas/Normal"
    panel(
        p,
        args.out,
        "escadas.png",
        [
            "salas/05-antes-saida",
            "salas/05-depois-saida",
            "salas/00-antes-saida",
            "salas/00-depois-saida",
        ],
    )
    panel(
        p,
        args.out,
        "laterais.png",
        [
            "salas/05-antes-oeste",
            "salas/05-depois-oeste",
            "salas/00-antes-leste",
            "salas/00-depois-leste",
        ],
    )
    panel(p, args.out, "retomada.png", ["sem-ajuste", "corrigido"])
    with ZipFile(args.out / "provas.zip", "w") as z:
        for name in ("provas", "exteriores"):
            for file in sorted((args.root / name).rglob("*")):
                if file.is_file():
                    assert file.suffix in (".json", ".png") and not file.stem.endswith(
                        ("error", "falha")
                    )
                    z.writestr(
                        ZipInfo(file.relative_to(args.root).as_posix()),
                        file.read_bytes(),
                        compress_type=ZIP_DEFLATED,
                    )


if __name__ == "__main__":
    main()
