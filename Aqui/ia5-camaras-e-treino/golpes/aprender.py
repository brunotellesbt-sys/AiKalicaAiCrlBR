"""Read the four generated slots and exercise each native level/evolution offer."""

import argparse
from collections import defaultdict
import ctypes
import gzip
import json
from pathlib import Path
import tempfile

from auditar_sv import CATALOG, LAYOUT, ROOT, decode_database, sha
from batalha import FIELD, Run, Services, party

MON = 0x020365CC
LEVELS = (1, 5, 20, 50, 100)


def verify(svc, db, expected):
    slots = party(svc)
    padded = expected + [0] * (4 - len(expected))
    pp = [db["moves"][m]["pp"] if m else 0 for m in padded]
    assert list(slots) == padded + pp, (slots, padded, pp)
    return slots


def offer(svc, db, level, wanted):
    # Test each group in isolation so no replacement UI or previously known move can hide an offer.
    for slot, m in enumerate(party(svc)[:4]):
        if m:
            svc.native(0x0820E738, 0, 0, slot)
    function = 0x081C63FC if level else 0x081CD098
    arguments = [level] if level else []
    for i, move in enumerate(wanted):
        result = svc.native(function, MON, int(i == 0), *arguments)
        assert result == move, (level, result, move)
    assert not svc.native(function, MON, int(not wanted), *arguments)
    return verify(svc, db, wanted)


def check(svc, db, sid):
    rows = db["species"][sid]["learnset"]
    initial = {}
    for level in LEVELS:
        svc.native(0x081C6FB8, MON)
        svc.c.write8(0x020365C4, 0)
        assert svc.native(0x0820EAA0, sid, level, 0) == 0
        assert int.from_bytes(svc.block(MON, 0)[2][:2], "little") & 2047 == sid
        assert svc.c.read8(MON + 84) == level
        expected = []
        for at, move in rows:
            if at > level:
                break
            if at and move not in expected:
                expected = (expected + [move])[-4:]
        initial[level] = verify(svc, db, expected)
    by_level = defaultdict(list)
    for at, move in rows:
        if at > 1:
            by_level[at].append(move)
    learned = {at: offer(svc, db, at, group) for at, group in by_level.items()}
    # This engine also iterates level-100 entries in the evolution routine.
    evolution = offer(svc, db, 0, [move for at, move in rows if at in (0, 100)])
    return dict(id=sid, criacao=initial, nivel=learned, evolucao=evolution)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("core", type=Path)
    parser.add_argument("ed", choices=["Normal", "Hard"])
    parser.add_argument("rom", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "mods/hoenn/gen1-4-surf-v12/manifest.json").read_bytes())
    assert sha(args.rom) == manifest[args.ed]["rom_sha256"]
    db = decode_database(args.rom.read_bytes(), LAYOUT)
    canonical = json.loads(CATALOG.read_bytes())["canonical_species"]
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{args.ed.lower()}-24-insignias.sav"
    entries = {}
    with tempfile.TemporaryDirectory() as td:
        run = Run(core, args.rom, seed, Path(td), FIELD)
        try:
            svc = Services(run)
            for dex in range(1, 494):
                if dex % 50 == 0:
                    print(args.ed, dex, flush=True)
                try:
                    entries[dex] = check(svc, db, canonical[str(dex)])
                except AssertionError as e:
                    raise AssertionError((args.ed, dex, e.args)) from e
        finally:
            core.stop()
    report = dict(rom=sha(args.rom), semente=sha(seed), especies=entries)
    args.out.write_bytes(gzip.compress(json.dumps(report, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    main()
