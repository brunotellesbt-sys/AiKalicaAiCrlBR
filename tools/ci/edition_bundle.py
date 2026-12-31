"""Build the Actions download from the same catalogs used by the player."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
from shutil import copyfile

GEN14 = {f"Pokemon-Journey-Gen1-4-{mode}.gba" for mode in ("Normal", "Hard")}
EDITIONS = GEN14 | {f"Pokemon-Journey-Gen1-9-{mode}.gba" for mode in ("Normal", "Hard")}


def bundle(site, output):
    games = site / "games"
    catalog = json.loads((games / "versions.json").read_bytes())
    review = json.loads((games / "review.json").read_bytes())
    variants = catalog["variants"]
    if (catalog["validated"] is not True or len(variants) != len(EDITIONS)
            or {v["file"] for v in variants} != EDITIONS
            or review["file"] != "Pokemon-Journey-TESTE.gba"):
        raise ValueError("Incomplete edition catalog")

    # Restrict the download to the five ROMs, both referenced maps and the
    # catalogs. In particular, never glob the staging tree (saves, logs, etc.).
    common = catalog["atlas"]
    if common["file"] != "atlas-atual.png":
        raise ValueError("Unexpected default atlas")
    assets = {Path(common["file"]): common}
    for row in [*variants, review]:
        assets[Path("games") / row["file"]] = row
        if row["file"] in GEN14:
            chart = row["atlas"]
            if chart["file"] != "atlas-gen1-4.png":
                raise ValueError("Missing Gen 1–4 atlas")
            path = Path(chart["file"])
            if assets.setdefault(path, chart) != chart:
                raise ValueError("Gen 1–4 charts disagree")

    (output / "games").mkdir(parents=True)
    for path, metadata in assets.items():
        target = output / path
        copyfile(site / path, target)
        with target.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != metadata["sha256"]:
                raise ValueError(f"Wrong digest for {path}")
        if path.suffix == ".gba" and target.stat().st_size != metadata["bytes"]:
            raise ValueError(f"Wrong size for {path}")
    for filename in ("versions.json", "review.json"):
        copyfile(games / filename, output / "games" / filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    bundle(args.site, args.output)
