"""Run creation and learning for all alternate Gen 1–4 IDs plus targeted legality checks."""

import argparse
import csv
import ctypes
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EDITIONS = ("Normal", "Hard")
JOINT = ROOT / "mods/hoenn/gen1-4-pallet-welcome/joint.json"

sys.path.insert(0, str(HERE.parent))
from auditar_sv import CATALOG, DB, NONLEVEL, LAYOUT, decode_database, extract

# Five costumes and five appliances. Keep form moves out of TM and egg sources.
COSTUMES = {1010: 309, 1011: 556, 1012: 577, 1013: 604, 1014: 560}
APPLIANCES = {1064: 315, 1065: 56, 1066: 59, 1067: 403, 1068: 437}
SIGNATURE = COSTUMES | APPLIANCES
TEACH, EGG, BOSS = 0x081CA094, 0x08104250, 0x081732CC


def digest(data):
    return sha256(data).hexdigest()


def expected_rom(ed):
    compiled = json.loads(JOINT.read_bytes())[ed]["target"]
    release = ROOT / "mods/hoenn/gen1-4-fachadas-tutor/manifest.json"
    assert compiled == json.loads(release.read_bytes())[ed]["rom_sha256"]
    return compiled


def matrix():
    with (HERE.parent / "repertorios.tsv").open() as f:
        return {int(row["id"]): row for row in csv.DictReader(f, delimiter="\t")}


def families():
    catalog = json.loads(CATALOG.read_bytes())
    base = catalog["canonical_species"]
    rows = matrix()
    alternates = {sid: base[row["dex"]] for sid, row in rows.items() if sid != base[row["dex"]]}
    assert len(alternates) == 208 and len(rows) == 701
    return alternates


def probes(tables):
    # For each differing exception, test every distinct move on both sides, including
    # the levels just below and at each award. A TM or egg source can also allow it.
    rows = matrix()
    requests = set()
    for sid, base in families().items():
        if rows[sid]["grupo"] == "direto":
            continue
        left, right = tables[str(sid)], tables[str(base)]
        for i, (a, b) in enumerate(zip(left, right)):
            for entry in a ^ b:
                level, move = entry if i == 0 else (100, entry)
                for target in (sid, base):
                    requests.add((target, move, 100))
                    if i == 0:
                        requests.add((target, move, max(level, 1)))
                        if level > 1:
                            requests.add((target, move, level - 1))
    for variants, extra in [(COSTUMES, [25, 1009]), (APPLIANCES, [479])]:
        for sid in [*variants, *extra]:
            for move in variants.values():
                requests.add((sid, move, 100))
    return sorted(requests)


def validate(svc, tables):
    results = {}
    for sid, move, level in probes(tables):
        learned, teachable, egg = tables[str(sid)]
        key = f"{sid}/{move}"
        if key not in results:
            tm = svc.native(TEACH, sid, move)
            breed = svc.native(EGG, sid, move)
            assert (tm, breed) == (move in teachable, move in egg), (key, tm, breed)
            results[key] = dict(maquina_tutor=tm, ovo=breed, chefe={})
        valid = svc.native(BOSS, sid, move, level)
        expected = (
            move in teachable
            or move in egg
            or SIGNATURE.get(sid) == move
            or any(m == move and at <= level for at, m in learned)
        )
        assert valid == expected, (key, level, valid, expected)
        results[key]["chefe"][level] = valid
    return results


def main():
    from aprender import check, FIELD, Run, Services

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    ed = args.edition
    rom = args.folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    raw = rom.read_bytes()
    assert digest(raw) == expected_rom(ed)
    db = decode_database(raw, LAYOUT)
    catalog = json.loads(CATALOG.read_bytes())
    tables, _ = extract(
        raw, catalog, json.loads(DB.read_bytes()), json.loads(NONLEVEL.read_bytes())["species"]
    )
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    entries = {}
    with tempfile.TemporaryDirectory() as td:
        run = Run(core, rom, seed, Path(td), FIELD)
        try:
            svc = Services(run)
            assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2
            for sid in sorted(families()):
                try:
                    entries[sid] = check(svc, db, sid)
                except AssertionError as exc:
                    raise AssertionError((sid, exc.args)) from exc
            print(ed, len(entries), "formas", flush=True)
            legal = validate(svc, tables)
        finally:
            core.stop()
    report = dict(rom=digest(raw), semente=digest(seed.read_bytes()), formas=entries, consultas=legal)
    out = args.folder / f"nativo-{ed}.json.gz"
    out.write_bytes(gzip.compress(json.dumps(report, separators=(",", ":")).encode(), mtime=0))
    print(ed, len(legal), "pares", sum(len(v["chefe"]) for v in legal.values()), "consultas de chefe")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
