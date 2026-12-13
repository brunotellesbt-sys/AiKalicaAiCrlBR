"""Reconstruct the 305 exceptions and 249 moves from the exact Showdown data pinned by the project."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha1
import json
from pathlib import Path
import re
import struct
import subprocess

from nativo import expected_rom, CATALOG, DB, EDITIONS, HERE, NONLEVEL, SIGNATURE, digest, extract, matrix

COLUMNS = ("nivel", "maquina_tutor", "ovo")
FILES = ("excecoes.tsv", "diferencas.tsv", "golpes.tsv")


def sources(folder, ref):
    # Do not load TypeScript until the Git object ID matches the pinned input.
    data = {}
    for row in ref["provenance"]["files"]:
        name = row["file"]
        assert name in ("learnsets", "moves", "pokedex")
        file = (folder / f"{name}.ts").resolve()
        raw = file.read_bytes()
        obj = b"blob " + str(len(raw)).encode() + b"\0" + raw
        assert sha1(obj).hexdigest() == row["git_blob_sha"] and len(raw) == row["bytes"]
        code = f"const m=await import({json.dumps(file.as_uri())});process.stdout.write(JSON.stringify(m.{name.capitalize()}));"
        data[name] = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", code]))
    return data


def normalize(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def sources_for_levels(key, learn, ids):
    levels = defaultdict(set)
    for move, tags in learn.get(key, {}).get("learnset", {}).items():
        for tag in tags:
            if m := re.fullmatch(r"([1-9])L(\d+)", tag):
                levels[int(m[1])].add((int(m[2]), ids[move]))
    return levels


def nonlevel(key, data, ids):
    # Project transfer policy: follow pre-evolutions and explicit form parents.
    learn, dex = data["learnsets"], data["pokedex"]
    seen = set()
    todo = [key]
    tm, egg = set(), set()
    while todo:
        base = todo.pop()
        if not base or base in seen:
            continue
        seen.add(base)
        info = dex.get(base, {})
        if base not in learn:
            todo.append(normalize(info.get("changesFrom") or info.get("baseSpecies", "")))
            continue
        for name, tags in learn[base].get("learnset", {}).items():
            if any(re.match(r"^[1-9][MT]", t) for t in tags):
                tm.add(ids[name])
            if any(re.match(r"^[1-9]E", t) for t in tags):
                egg.add(ids[name])
        for parent in ("prevo", "changesFrom"):
            todo.append(normalize(info.get(parent, "")))
    return tm, egg


def describe(values, names):
    def label(value):
        if isinstance(value, tuple):
            return f"{value[0]}/{names[value[1]]}"
        return names[value]

    return ",".join(label(v) for v in sorted(values)) or "-"


def compare(tables, ref, other, data, catalog):
    names = {int(i): row["key"] for i, row in ref["moves"].items()}
    ids = {k: i for i, k in names.items()}
    learn = data["learnsets"]
    exceptions, differences = [], []
    for sid, entry in sorted(matrix().items()):
        group = entry["grupo"]
        if group == "direto":
            continue
        base = catalog["canonical_species"][entry["dex"]]
        actual = tables[str(sid)]
        canonical = tables[str(base)]
        native = ref["species"].get(str(sid), {})
        key = native.get("key", "")
        if key:
            info = data["pokedex"][key]
            if info.get("isCosmeticForme"):
                info = data["pokedex"][normalize(info["baseSpecies"])]
            assert info["num"] == int(entry["dex"])
        if sid in SIGNATURE:
            special = names[SIGNATURE[sid]]
            assert any(re.fullmatch("[1-9]R", t) for t in learn[key]["learnset"][special])
        tm_key = other["species"][str(sid)]["reference_key"]
        assert nonlevel(tm_key, data, ids) == actual[1:], sid
        levels = sources_for_levels(key, learn, ids)
        most_recent = max(levels, default=None)
        direct = "sem_tabela"
        if levels:
            direct = "igual" if actual[0] == levels[most_recent] else "diferente"
        # Review the specific game where a special form existed, separately
        # from the maximum L tag in Showdown's multi-generation learnset.
        historical = key
        gen = most_recent
        if group == "LGPE":
            gen = 7
        if 1010 <= sid <= 1014:
            historical = normalize(data["pokedex"][key]["changesFrom"])
            assert historical == "pikachucosplay"
            gen = 6
        missing = extra = "-"
        if gen:
            reference = sources_for_levels(historical, learn, ids)[gen]
            assert reference
            missing = describe(reference - actual[0], names)
            extra = describe(actual[0] - reference, names)
        changed = [col for col, a, b in zip(COLUMNS, actual, canonical) if a != b]
        if changed:
            row = dict(id=sid, especie=entry["especie"], principal=base)
            for col, a, b in zip(COLUMNS, actual, canonical):
                row[f"{col}_so_forma"] = describe(a - b, names)
                row[f"{col}_so_principal"] = describe(b - a, names)
            differences.append(row)
        exceptions.append(
            dict(
                id=sid,
                dex=entry["dex"],
                especie=entry["especie"],
                grupo=group,
                principal=base,
                difere_da_principal=",".join(changed) or "-",
                chave=key or "-",
                tabela_nivel_compartilhada_com=native.get("inherits_species_id", "-"),
                geracao_local=native.get("reference_generation", "-"),
                ultima_L_propria=most_recent or "-",
                comparacao_L_propria=direct,
                fonte_nivel_revisao=historical if gen else "-",
                geracao_revisao=gen or "-",
                so_revisao=missing,
                so_rom=extra,
                chave_maquina_ovo=tm_key,
            )
        )
    assert len(exceptions) == 305 and len(differences) == 23
    return exceptions, differences


def move_name(raw, mid):
    addr = struct.unpack_from("<I", raw, 0xA8CAAC + 68 * mid)[0] - 0x08000000
    assert 0 <= addr < len(raw)
    text = raw[addr : addr + 60]
    end = text.index(255)
    chars = {0: " ", 0xAE: "-", 0xB4: "'", 0xB8: ","}
    for start, letters in [
        (0xBB, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        (0xD5, "abcdefghijklmnopqrstuvwxyz"),
        (0xA1, "0123456789"),
    ]:
        chars.update(enumerate(letters, start))
    return "".join(chars[b] for b in text[:end])


def moves(raw, tables, ref, data):
    audit = json.loads((HERE.parent / "auditoria.json").read_bytes())
    counts = [Counter() for _ in COLUMNS]
    for level, tm, egg in tables.values():
        counts[0].update({m for _, m in level})
        counts[1].update(tm)
        counts[2].update(egg)
    rows = []
    for mid in audit["golpes"]["fora_da_amostra"]:
        key = ref["moves"].get(str(mid), {}).get("key", "-")
        name = move_name(raw, mid)
        if key != "-":
            group = data["moves"][key]["isNonstandard"]
        else:
            # Names in the Z and Max ranges can differ from the reference keys.
            assert 848 <= mid <= 934
            group = "Z" if mid <= 882 else "Max" if mid <= 901 else "G-Max"
            assert group == "Z" or name.startswith(group + " ")
        rows.append(
            dict(
                id=mid,
                nome=name,
                chave=key,
                grupo=group,
                **{col: counter[mid] for col, counter in zip(COLUMNS, counts)},
            )
        )
    assert len(rows) == 249
    return rows


def write(file, rows):
    with file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Temporary combined builds and original TypeScript files")
    folder = parser.parse_args().folder
    ref = json.loads(DB.read_bytes())
    other = json.loads(NONLEVEL.read_bytes())
    catalog = json.loads(CATALOG.read_bytes())
    assert ref["provenance"] == other["provenance"]
    source = sources(folder, ref)
    baseline = None
    for ed in EDITIONS:
        raw = (folder / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
        assert digest(raw) == expected_rom(ed)
        tables, stats = extract(raw, catalog, ref, other["species"])
        outside = moves(raw, tables, ref, source)
        if baseline is not None:
            assert (tables, stats, outside) == baseline
        baseline = tables, stats, outside
    results = (*compare(tables, ref, other, source, catalog), outside)
    for file, rows in zip(FILES, results):
        write(folder / file, rows)
        print(file, len(rows))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
