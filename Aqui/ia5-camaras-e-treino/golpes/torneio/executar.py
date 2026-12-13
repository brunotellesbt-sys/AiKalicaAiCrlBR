"""Read generated moves and PP in unthrottled mGBA. No writes to the source battery."""

import argparse
import ctypes
import gzip
import json
from pathlib import Path
import struct
import sys
import tempfile

from compor import HERE, ROOT, EDITIONS, digest

PATCH = ROOT / "mods/hoenn/gen1-4-golpes-iniciais"
sys.path[:0] = [str(HERE.parent / "formas"), str(PATCH)]
from nativo import BOSS, matrix
from equipes import context, generate, MON, ENEMY, BANK, STRIDE
from pwt_catalog import load, eligible
from verificar import sources, legal
from iniciais import fix, apply

PWT = 0x02007068
LEVELS = (1, 5, 20, 50, 100)
ROUTES = ((0x0028, 6), (0x2513, 40), (0x2513, 100))
# gTrainers[normal][1..1902] without the PWT rows. This includes rematches and specials.
INDICES = (*range(1904, 3492), *range(3654, 3806))
TEAM = (260, 149, 376, 121, 445, 6)
SEED = 0x504


def hashes(ed, patch=PATCH):
    parent = "gen1-4-rivais-golpes" if patch == PATCH / "rivais" else "gen1-4-escadas-ligas"
    record = json.loads((patch / "manifest.json").read_bytes())[ed]
    original = json.loads((PATCH.parent / parent / "manifest.json").read_bytes())[ed]
    assert record["parent_sha256"] == original["rom_sha256"]
    return dict(base=record["parent_sha256"], corrigida=record["rom_sha256"])


def seed_path(ed):
    return ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"


def pokemon(svc, addr):
    sid = int.from_bytes(svc.block(addr, 0)[2][:2], "little") & 2047
    attacks = struct.unpack("<4H4B", svc.block(addr, 1)[2])
    return [sid, svc.c.read8(addr + 84), *attacks]


def create(svc, sid, level):
    svc.native(0x081C7020)
    svc.c.write8(0x020365C4, 0)
    assert svc.native(0x0820EAA0, sid, level, 0) == 0
    mon = pokemon(svc, MON)
    assert mon[:2] == [sid, level], (sid, level, mon)
    return mon[2:]


def survey(svc):
    rows = {}
    for sid in sorted(matrix()):
        levels = range(1, 101) if sid == 11 else LEVELS
        rows[sid] = {level: create(svc, sid, level) for level in levels}
    return rows


def seed_trainer(c, idx):
    # The four words written by SeedRng after 16 rounds of sfc32. Disable
    # AdvanceRandom in the frame interrupt only. Random32 still rolls every
    # level, personality and team choice normally inside the generator.
    a, b, x = 0, 0, SEED + idx
    for i in range(1, 17):
        a, b, x = b ^ (b >> 9), (9 * x) & 0xFFFFFFFF, (((x << 21) | (x >> 11)) + a + b + i) & 0xFFFFFFFF
    c.write8(0x02036FD5, 0)
    for j, value in enumerate((a, b, x, 17)):
        c.write32(0x03006C78 + 4 * j, value)


def campaign(svc, raw):
    result = []
    tables = sources()
    decisions = {}
    for loc, level in ROUTES:
        context(svc, loc, 0, 1, level)
        rows = []
        for idx in INDICES:
            off = BANK - 0x08000000 + idx * STRIDE
            label = raw[off + 34 : off + 48].split(b"\xff")[0]
            name = "".join(chr(65 + (v - 0xBB) % 26) if 0xBB <= v <= 0xEE else "-" for v in label)
            # Seed each input independently of other tests and boot timing.
            seed_trainer(svc.c, idx)
            count = generate(svc, idx, name)
            svc.c.write8(0x02036FD5, 1)
            mons = [pokemon(svc, ENEMY + 100 * j) for j in range(count)]
            for sid, at, *slots in mons:
                for move in set(slots[:4]) - {0} - legal(tables, sid, at):
                    key = f"{sid}/{at}/{move}"
                    if key not in decisions:
                        decisions[key] = svc.native(BOSS, sid, move, at)
            rows.append([idx, name, mons])
        result.append(dict(mapa=loc, nivel=level, equipes=rows))
    return dict(cenarios=result, consultas=decisions)


class WaitForBattle:
    """Allow the normal Services script to finish all six builds before reading RAM."""

    def __init__(self, run):
        self.run = run

    def __getattr__(self, name):
        return getattr(self.run.c, name)

    def frames(self, n, keys):
        self.run.c.frames(n, keys)
        for _ in range(64):
            if self.run.unlocked():
                return
            self.run.c.frames(4, 0)
        raise TimeoutError("JourneyPWTPrepareBattle")


def cup(svc):
    c = svc.c
    rows = load()
    assert svc.native(0x081757CC) == 4 and svc.native(0x081757E8) == len(rows)
    pools = []
    for generation in range(6):
        ids = [r["id"] for r in rows if svc.native(0x081757EC, r["id"], generation)]
        assert ids == ([r["id"] for r in eligible(rows, 4, generation)] if generation <= 4 else [])
        pools.append(ids)
    svc.native(0x081C7020)
    c.write8(0x020365C4, 0)
    for slot, sid in enumerate(TEAM):
        assert svc.native(0x0820EAA0, sid, 60, 0) == 0
        c.write8(0x02036534 + slot, slot + 1)

    def player():
        return [pokemon(svc, MON + i * 100) for i in range(6)]

    original = player()
    c.write8(PWT + 0x29FF, 6)
    c.write8(PWT + 0x2A00, 0)
    svc.c = WaitForBattle(svc.run)
    svc.native(0x08175BA4)
    assert c.read16(0x02001506) == 1
    entrants = [c.read16(PWT + 1200 + 2 * i) for i in range(c.read16(PWT + 0x29EE))]
    assert entrants == [65535, *pools[0]]
    teams = []
    for pos, idx in enumerate(entrants[1:], 1):
        c.write16(PWT + 0x29F0, pos)
        c.write8(PWT + 0x29FA, 1)
        trainer = svc.native(0x08175E50)
        assert trainer == 1589 + idx
        c.write8(0x020365C5, 0)
        svc.native(0x08176088)
        assert c.read8(0x020365C5) == 6
        party_now = player()
        assert all([a[0], 50, *a[2:]] == b for a, b in zip(original, party_now, strict=True))
        team = []
        for slot in range(6):
            mon = pokemon(svc, ENEMY + slot * 100)
            sid = svc.native(0x08175A90, idx, slot)
            assert mon[:2] == [sid, 50] and svc.native(0x08179688, sid)
            votes = [[svc.native(BOSS, sid, m, k) for k in (50, 100)] for m in mon[2:6] if m]
            team.append([mon, votes])
        teams.append([idx, rows[idx]["name"], trainer, team])
    svc.native(0x081764B8)
    svc.c = c
    assert player() == original and not c.read8(PWT + 0x2A01)
    return dict(grupos=pools, equipes=teams, antes=original, durante=party_now, depois=player())


def main():
    from batalha import FIELD, Services, Run

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("ed", choices=EDITIONS)
    parser.add_argument("base", type=Path)
    parser.add_argument("--rivais", action="store_true", help="Comparar com a base do #226")
    parser.add_argument("dest", type=Path)
    parser.add_argument("suite", choices=["criacao", "treinadores", "pwt"])
    args = parser.parse_args()
    ed = args.ed
    args.dest.mkdir(parents=True, exist_ok=True)
    pack = PATCH / "rivais" if args.rivais else PATCH
    seed = seed_path(ed)
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    base = (args.base / name).read_bytes()
    patch = (pack / f"{ed}.bps").read_bytes()
    assert apply(patch, base) == fix(base)
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    log = dict(semente=digest(seed.read_bytes()), roms=hashes(ed, pack))
    for version, raw in zip(log["roms"], [base, fix(base)], strict=True):
        assert digest(raw) == log["roms"][version]
        with tempfile.TemporaryDirectory() as td:
            rom = Path(td) / name
            rom.write_bytes(raw)
            run = Run(c, rom, seed, Path(td), FIELD)
            try:
                assert c.read8(c.read32(0x030052D0) + 30) & 7 == 2
                svc = Services(run)
                if args.suite == "criacao":
                    result = survey(svc)
                elif args.suite == "treinadores":
                    result = campaign(svc, raw)
                else:
                    result = cup(svc)
                log[version] = result
                print(ed, version, args.suite, flush=True)
            finally:
                c.stop()
    data = json.dumps(log, separators=(",", ":")).encode()
    (args.dest / f"{args.suite}-{ed}.json.gz").write_bytes(gzip.compress(data, mtime=0))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
