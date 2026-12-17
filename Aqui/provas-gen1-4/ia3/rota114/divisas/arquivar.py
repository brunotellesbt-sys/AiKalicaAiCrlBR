"""Keep every raw mGBA record and store identical PNG / battery bytes once."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def archive(root, target):
    seen = set()
    with ZipFile(target, "x") as z:
        for record in sorted(root.rglob("registro.json")):
            raw = record.read_bytes()
            row = json.loads(raw)
            folder = record.parent
            if {f.name for f in folder.iterdir()} != {"registro.json", *row["files"]}:
                raise ValueError(f"Missing or unlisted attachment at {record}")
            z.writestr(ZipInfo(record.relative_to(root).as_posix()), raw, ZIP_DEFLATED)
            for name, digest in sorted(row["files"].items()):
                content = (folder / name).read_bytes()
                if sha256(content).hexdigest() != digest:
                    raise ValueError(folder / name)
                if digest not in seen:
                    z.writestr(ZipInfo("blobs/" + digest), content, ZIP_DEFLATED)
                    seen.add(digest)


if __name__ == "__main__":
    archive(*map(Path, sys.argv[1:]))
