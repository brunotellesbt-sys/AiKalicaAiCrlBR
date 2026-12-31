"""Compare the two public Gen 1–4 downloads and chart with this checkout."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from urllib.request import urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PAGES = "https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/"
CHART = "atlas-gen1-4.png"


def pixels(data):
    with Image.open(BytesIO(data)) as im:
        return im.size, im.convert("RGBA").tobytes()


def check(read):
    proof = {}
    for name in ("index.html", "style.css", "player.js"):
        data = read(name)
        if data != (ROOT / "web" / name).read_bytes():
            raise ValueError(f"Player divergente em {name}")
        proof[name] = sha256(data).hexdigest()

    info = json.loads(read("games/versions.json"))
    if info["validated"] is not True:
        raise ValueError("Catálogo sem validação")
    sums = (ROOT / "roms/SHA256SUMS").read_text().splitlines()
    chart = run_path(str(ROOT / "tools/porymap/atlas_journey.py"))["chart"]
    atlas = read(CHART)
    proof[CHART] = sha256(atlas).hexdigest()
    for mode in ("Normal", "Hard"):
        name = f"Pokemon-Journey-Gen1-4-{mode}.gba"
        row, = [r for r in info["variants"] if r["file"] == name]
        rom = (ROOT / "roms" / name).read_bytes()
        digest = sha256(rom).hexdigest()
        if (row["max_national"] != 493 or row["sha256"] != digest
                or row["bytes"] != len(rom) or f"{digest}  {name}" not in sums):
            raise ValueError(f"Catálogo e ROM não coincidem em {name}")
        if read(f"games/{name}?sha256={digest}") != rom:
            raise ValueError(f"Download divergente em {name}")
        if row["atlas"] != {"file": CHART, "sha256": proof[CHART]} or pixels(chart(rom)) != pixels(atlas):
            raise ValueError(f"Atlas divergente em {name}")
        proof[name] = digest
    return proof


def published(path):
    with urlopen(PAGES + path, timeout=90) as response:
        return response.read()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, help="Pasta do site já baixado, para validação offline")
    site = parser.parse_args().site
    read = published if site is None else lambda path: (site / path.partition("?")[0]).read_bytes()
    print(json.dumps(check(read), indent=2, sort_keys=True))
