"""Nomes públicos de Sevii. Preserva as chaves dos mapas e o início de cada texto."""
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
encode = run_path(str(HERE.parent / "gen1-4-dialogos-ingles/montar.py"))["encode"]
NAMES = json.loads((ROOT / "web/sevii-names.json").read_text())


def install(data, edition):
    return common["transform"](data, edition, False, HERE)


def parent(data, edition):
    return common["transform"](data, edition, True, HERE)


def catalog():
    signs = {
        "ONE": ("Friends Gather at Knot Island", "Where friends meet"),
        "TWO": ("Boon Island for Two", "Gifts of the cape"),
        "THREE": ("Kin Island of Family Bonding", "Across Bond Bridge"),
        "FOUR": ("The Warm, Blue, Floe Island", "Home of Icefall Cave"),
        "FIVE": ("Chrono Island: Where Time Goes", "Where time stands still"),
        "SIX": ("Fortune Island of Aged Wisdom", "Secrets carved in stone"),
        "SEVEN": ("Quest Island of Infinity", "Where the ruins await"),
    }
    for number, (old, new) in signs.items():
        name = NAMES[f"MAPSEC_{number}_ISLAND"].upper()
        yield f"{number} ISLAND|{old}", f"{name}|{new}"
        yield f"{number} ISLAND", name
    yield "THREE|ISLAND", "KIN|ISLE"
    yield "THREE ISLE PATH", "KIN ISLE PATH"
    yield "THREE ISLE PORT", "KIN ISLE PORT"
    yield "FIVE ISLE MEADOW", "CHRONO MEADOW"
    yield "SIX ISLE PORT", "RUNE PORT"
    yield "A pass for ferries|between One, Two,|and Three Island.", "A ferry pass for|Knot, Boon and|Kin Isles."


def rename(data, edition):
    base = HERE.parent / "gen1-4-ilhotas-surf/manifest.json"
    if sha256(data).hexdigest() != json.loads(base.read_bytes())[edition]["rom_sha256"]:
        raise ValueError(f"Base divergente em {edition}")
    replacements = {}
    for old, new in catalog():
        if len(new) > len(old) or new.count("|") != old.count("|"):
            raise ValueError(old)
        replacements[encode(old)] = encode(new)
    # Placas inteiras precedem o nome isolado. O mesmo diálogo pode citar a ilha duas vezes.
    pattern = re.compile(b"|".join(re.escape(k) for k in sorted(replacements, key=len, reverse=True)))
    result = bytearray(data)
    counts = dict.fromkeys(replacements, 0)
    end = 0
    for match in pattern.finditer(data):
        counts[match[0]] += 1
        start = match.start()
        if start < end:
            continue
        end = data.index(255, start)
        text = pattern.sub(lambda m: replacements[m[0]], data[start:end])
        result[start:end] = text.ljust(end - start, b"\xff")
    if not all(counts.values()) or sum(counts.values()) != 89:
        raise ValueError(f"Rever o catálogo de Sevii: {list(counts.values())}")
    return bytes(result)


def build(source, output):
    sys.path.insert(0, str(ROOT / "tools/porymap"))
    import migrar

    originals = migrar.pair(source)
    final = {ed: rename(data, ed) for ed, data in originals.items()}
    with TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        migrar.export(project, final)
        migrar.check_archive(project, migrar.ARCHIVE)
        migrar.save_pair(output, originals, final, set(), project)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
