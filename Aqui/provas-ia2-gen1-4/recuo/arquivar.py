"""Empacota as partidas de teste, sem incluir ROMs ou estados instantâneos."""

from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256


def pack(folder, dest):
    with ZipFile(dest, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(folder.rglob("*")):
            if f.suffix in (".json", ".png", ".sav", ".tsv") and f.is_file():
                z.write(f, f.relative_to(folder))
    with ZipFile(dest) as z:
        assert z.testzip() is None
    print(sha256(dest.read_bytes()).hexdigest(), dest)


if __name__ == "__main__":
    pack(Path(sys.argv[1]), Path(sys.argv[2]))
