"""Reunir rodadas completas. A última rodada indicada prevalece por par."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from inventario import inventory, rom


def pack(edition, sources, dest):
    cart = rom(edition).read_bytes()
    digest = sha256(cart).hexdigest()
    rows = inventory(cart)
    files = {}
    missing = []
    for key, entry in sorted(rows.items()):
        if not entry["choices"]:
            continue
        log = key + ".json"
        src = next((s/edition for s in reversed(sources) if (s/edition/log).exists()), None)
        if src is None:
            missing.append(key)
            continue
        record = json.loads((src/log).read_bytes())
        if record["name"] != key or record["rom"] != digest or len(record["steps"]) != 31:
            raise ValueError(log)
        names = [log, *(f"{key}-{i}.png" for i in (0, 1, 2, 30))]
        if "Scene064" in key:
            names.extend([key+".sav", key+"-continue.png"])
        for name in names:
            files[name] = src / name
    if missing:
        raise ValueError((edition, missing))
    with ZipFile(dest / (edition + ".zip"), "w") as archive:
        for name, path in sorted(files.items()):
            archive.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("sources", type=Path, nargs="+")
    args = parser.parse_args()
    for ed in ("Normal", "Hard"):
        pack(ed, args.sources, args.dest)
