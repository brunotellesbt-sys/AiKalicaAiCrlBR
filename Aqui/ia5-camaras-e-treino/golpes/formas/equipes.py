"""Generate actual campaign rosters, read all four slots and consult JourneyBossMoveLegal."""

import argparse
import ctypes
import gzip
import json
import struct
import tempfile
from pathlib import Path

from nativo import expected_rom, BOSS, EDITIONS, ROOT, digest

# Absolute record indices in the compiled trainer bank, not script trainer IDs.
BANK, STRIDE = 0x084DBC78, 52
MON = 0x020365CC
ENEMY = MON + 600
GYMS = [
    (2168, 0x0B03, "ROXANNE"),
    (2169, 0x0303, "BRAWLY"),
    (2170, 0x0A00, "WATTSON"),
    (2171, 0x0401, "FLANNERY"),
    (2172, 0x0801, "NORMAN"),
    (2173, 0x0C01, "WINONA"),
    (2174, 0x0E00, "TATE-LIZA"),
    (2175, 0x0F00, "JUAN"),
    (3071, 0x2802, "BROCK"),
    (3072, 0x2905, "MISTY"),
    (3073, 0x2B06, "LT--SURGE"),
    (3074, 0x2C10, "ERIKA"),
    (3075, 0x2D03, "KOGA"),
    (3076, 0x2E00, "BLAINE"),
    (3077, 0x3003, "SABRINA"),
    (3453, 0x2701, "BLUE"),
]
LEAGUE = [
    (2164, 0x1000, "SIDNEY"),
    (2165, 0x1001, "PHOEBE"),
    (2166, 0x1002, "GLACIA"),
    (2167, 0x1003, "DRAKE"),
    (2238, 0x1004, "WALLACE"),
    (3067, 0x234B, "LORELEI"),
    (3068, 0x234C, "BRUNO"),
    (3069, 0x234D, "AGATHA"),
    (3070, 0x234E, "LANCE"),
    *((i, 0x234F, "TERRY") for i in range(3095, 3098)),
]


def cases():
    for idx, loc, name in GYMS:
        for rank in range(8):
            yield "ginasio", idx, loc, name, rank, 2 if rank == 0 else 6, 6 + rank * 6
    for idx, loc, name in LEAGUE:
        yield "liga", idx, loc, name, 8, 6, 60
    # All historical rows are checked, including unused variants. No story triggers here.
    for idx in range(3454, 3466):
        for level in (5, 40, 70):
            yield (
                "encontro",
                idx,
                0x2516 if idx < 3460 else 0x0015,
                "EREN" if idx < 3460 else "LUFFY",
                0,
                6,
                level,
            )
    for i, name in enumerate(("RED", "LEAF", "BRENDAN", "MAY")):
        for stage, loc in enumerate((0x2505, 0x0001, 0x252E, 0x4C11)):
            yield "rival", 1300 + 4 * i + stage, loc, name, 0, 6, 10 + 10 * stage


def context(svc, loc, rank, size, level):
    # Isolated input to the generator, following validate_trainer_levels.py. Never saved.
    c = svc.c
    sb = c.read32(0x030052CC)
    kanto = loc >> 8 >= 35 and loc != 0x4C11
    c.write8(sb + 4, loc >> 8)
    c.write8(sb + 5, loc & 255)
    c.write8(0x030067D1, int(kanto))
    for first in (0xB5D, 0x1AB0):
        for j in range(8):
            flag = first + j
            at = sb + 0x1E30 + flag // 8
            mask = 1 << (flag % 8)
            on = j < rank and (first == 0x1AB0) == kanto
            c.write8(at, (c.read8(at) & ~mask) | (mask if on else 0))
    for j in range(6):
        svc.native(0x081C6FB8, MON + 100 * j)
    c.write8(0x020365C4, 0)
    for _ in range(size):
        assert svc.native(0x0820EAA0, 25, level, 0) == 0


def generate(svc, idx, name):
    c = svc.c
    row = BANK + idx * STRIDE
    label = bytes(c.read8(row + 34 + j) for j in range(14)).split(b"\xff")[0]
    decoded = "".join(chr(65 + (v - 0xBB) % 26) if 0xBB <= v <= 0xEE else "-" for v in label)
    assert decoded == name, (idx, name, decoded)
    assert svc.run.unlocked()
    # Services.native bridges three arguments. This local test bridge supplies r3=8
    # (BATTLE_TYPE_TRAINER) to CreateNPCTrainerPartyFromTrainer and waits for completion.
    stub = 0x0203AEC0 + 256
    code = bytes.fromhex("00b5064806490022064b9c46082300f003f80549086000bd6047c046")
    code += struct.pack("<4I", ENEMY, row, 0x080871BD, stub + 80)
    for i, v in enumerate(code):
        c.write8(stub + i, v)
    ctx = 0x030017D0
    c.write32(stub + 80, 0)
    c.write32(ctx, 0x100)
    for i, v in enumerate(b"\x23" + struct.pack("<I", stub | 1) + b"\x02"):
        c.write8(ctx + 16 + i, v)
    c.write32(ctx + 8, ctx + 16)
    c.write8(ctx - 4, 1)
    c.write8(ctx - 3, 0)
    for _ in range(32):
        c.frames(4, 0)
        if svc.run.unlocked():
            break
    count = c.read32(stub + 80)
    assert svc.run.unlocked() and 1 <= count <= 6, (idx, count)
    return count


def inspect(svc, idx, name):
    party = []
    for n in range(generate(svc, idx, name)):
        address = ENEMY + n * 100
        sid = int.from_bytes(svc.block(address, 0)[2][:2], "little") & 2047
        level = svc.c.read8(address + 84)
        slots = struct.unpack("<4H4B", svc.block(address, 1)[2])
        assert sid and 1 <= level <= 100 and slots[0], (idx, sid, level, slots)
        rejected = [m for m in slots[:4] if m and not svc.native(BOSS, sid, m, level)]
        party.append(dict(id=sid, nivel=level, golpes=slots, recusados=rejected))
    return party


def main():
    from batalha import FIELD, Run, Services

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("edition", choices=EDITIONS)
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    ed = args.edition
    rom = args.folder / f"Pokemon-Journey-Gen1-4-{ed}.gba"
    sha = digest(rom.read_bytes())
    assert sha == expected_rom(ed)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    rows = []
    with tempfile.TemporaryDirectory() as td:
        run = Run(c, rom, seed, Path(td), FIELD)
        svc = Services(run)
        try:
            for group, idx, loc, name, rank, size, level in cases():
                context(svc, loc, rank, size, level)
                result = inspect(svc, idx, name)
                rows.append(
                    dict(
                        grupo=group,
                        registro=idx,
                        nome=name,
                        mapa=loc,
                        insignias=rank,
                        jogador=[size, level],
                        equipe=result,
                    )
                )
        finally:
            c.stop()
    report = dict(rom=sha, semente=digest(seed.read_bytes()), casos=rows)
    data = json.dumps(report, separators=(",", ":")).encode()
    (args.folder / f"equipes-{ed}.json.gz").write_bytes(gzip.compress(data, mtime=0))
    print(ed, len(rows), "equipes", sum(len(r["equipe"]) for r in rows), "membros")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
