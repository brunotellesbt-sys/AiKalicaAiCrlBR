"""Apply the English dialogue catalog to the two Gen 1–4 builds from #316."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
common = run_path(str(HERE.parent / "gen1-4-sem-bases/montar.py"))
alphabet = run_path(str(HERE.parent / "gen1-4-rotas-surf/montar.py"))["ALPHABET"]
variables = {"{STR_VAR_1}": b"\xfd\x02", "{STR_VAR_2}": b"\xfd\x03"}


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def catalog():
    with (HERE / "english.tsv").open(encoding="utf-8") as rows:
        for row in csv.DictReader(rows, delimiter="\t"):
            yield int(row["offset"], 16), int(row["bytes"]), row["text"]


def encode(text):
    return b"".join(
        variables[token] if token in variables else bytes([alphabet[token]])
        for token in re.findall(r"\{[^}]+\}|.", text)
    )


def translate(data, edition):
    previous = json.loads(
        (HERE.parent / "gen1-4-divisas-mar/manifest.json").read_bytes()
    )
    if sha256(data).hexdigest() != previous[edition]["rom_sha256"]:
        raise ValueError(f"Expected the #316 {edition} ROM")
    result = bytearray(data)
    end = -1
    for offset, size, text in catalog():
        if offset <= end or data.index(0xFF, offset) != offset + size:
            raise ValueError(f"Invalid text range at {offset:#x}")
        end = offset + size
        before = data[offset:end]
        after = encode(text)
        controls = rb"\xfd.|[\xfb\xfe]"
        if re.findall(controls, before) != re.findall(controls, after):
            raise ValueError(f"Changed dialog controls at {offset:#x}")
        if not after or len(after) > size:
            raise ValueError(f"Text does not fit at {offset:#x}")
        result[offset:end] = after.ljust(size, b"\xff")
    return bytes(result)


def build(source, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    originals = migrar.pair(source)
    final = {ed: translate(data, ed) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        migrar.export(project, final)
        migrar.check_archive(project, migrar.ARCHIVE)
        migrar.save_pair(output, originals, final, set(), project)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
