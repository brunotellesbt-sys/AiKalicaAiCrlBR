"""Measure Frustration after checking Whitney's real PWT Lopunny."""

import argparse
import ctypes
import json
from pathlib import Path
import tempfile

from ensaiar import EDITIONS, MOD, seed_path, digest, ENEMY, pokemon, create
from executar import TEAM, PWT, WaitForBattle, seed_trainer
from batalha import FIELD, USER, FOE, Services, Run, visit
from provas import challenge, BATTLE


def menu(c):
    return c.read32(0x030067D8) == BATTLE and c.read32(0x030024FC) == 0x0805ED8D


def whitney(svc):
    c = svc.c
    svc.native(0x081C7020)
    c.write8(0x020365C4, 0)
    for i, sid in enumerate(TEAM):
        assert svc.native(0x0820EAA0, sid, 60, 0) == 0
        c.write8(0x02036534 + i, i + 1)
    c.write8(PWT + 0x29FF, 6)
    c.write8(PWT + 0x2A00, 0)
    svc.c = WaitForBattle(svc.run)
    svc.native(0x08175BA4)
    assert c.read16(0x02001506) == 1
    ids = [c.read16(PWT + 1200 + 2 * i) for i in range(c.read16(PWT + 0x29EE))]
    c.write16(PWT + 0x29F0, ids.index(16))
    c.write8(PWT + 0x29FA, 1)
    assert svc.native(0x08175E50) == 1605
    svc.native(0x08176088)
    mon = ENEMY + 500
    info = pokemon(svc, mon)
    friendship = svc.block(mon, 0)[2][9]
    assert info[:3] == [428, 50, 218] and info[6] == 20 and friendship == 0
    svc.native(0x081764B8)
    svc.c = c
    return dict(equipe=info, amizade=friendship)


def turn(run, friendship):
    c = run.c
    assert c.read16(USER) == 428 and c.read16(USER + 12) == 218
    c.write8(USER + 45, friendship)
    c.write16(USER + 2, 100)
    c.write16(FOE + 4, 100)
    c.write16(FOE + 6, 15)
    c.write16(FOE + 42, 300)
    c.write16(FOE + 46, 300)
    c.write16(FOE + 32, 46)
    for i in range(4):
        c.write16(FOE + 12 + 2 * i, 150)
        c.write8(FOE + 37 + i, 30)
    pp = c.read8(USER + 37)
    run.press(1, wait=50)
    run.press(1, wait=25)
    assert c.read16(0x02000298) == 218
    for _ in range(320):
        if c.read8(0x020002AC) == 1 and menu(c):
            break
        c.frames(8, 0)
    else:
        raise AssertionError("Fim do turno")
    return dict(amizade=friendship, dano=300 - c.read16(FOE + 42), pp=[pp, c.read8(USER + 37)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("roms", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    c.state_size.restype = ctypes.c_size_t
    for ed in EDITIONS:
        rom = args.roms / f"Pokemon-Journey-Gen1-4-{ed}.gba"
        seed = seed_path(ed)
        log = dict(rom=digest(rom.read_bytes()), save=digest(seed.read_bytes()))
        assert log["rom"] == json.loads((MOD / "manifest.json").read_bytes())[ed]["rom_sha256"]
        with tempfile.TemporaryDirectory() as td:
            run = Run(c, rom, seed, Path(td), FIELD)
            try:
                svc = Services(run)
                seed_trainer(c, 428)
                create(svc, 428, 50)
                c.write8(0x02036FD5, 1)
                svc.native(0x0820E738, 0, 218, 0)
                assert visit(run, "Cerulean")
                challenge(run, "Cerulean")
                for _ in range(140):
                    if menu(c):
                        break
                    if c.read32(0x030067D8) != BATTLE:
                        run.press(1, wait=56)
                    elif c.read32(0x030024FC) == 0x080637F5:
                        run.press(2, wait=15)
                    else:
                        c.frames(8, 0)
                assert menu(c) and c.read16(FOE) == 150 and c.read8(0x020002AC) == 0, (
                    ed,
                    hex(c.read32(0x030024FC)),
                    c.read16(FOE),
                    c.read8(0x020002AC),
                )
                assert c.read8(USER + 44) == 50
                state = ctypes.create_string_buffer(c.state_size())
                assert c.get_state(state)
                rows = []
                for friendship in (0, 128, 255):
                    assert c.put_state(state)
                    rows.append(turn(run, friendship))
                print(ed, rows, flush=True)
                log["turnos"] = rows
            finally:
                c.stop()
            run = Run(c, rom, seed, Path(td), FIELD)
            try:
                log["whitney"] = whitney(Services(run))
            finally:
                c.stop()
        (args.out / f"amizade-{ed}.json").write_text(json.dumps(log, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
