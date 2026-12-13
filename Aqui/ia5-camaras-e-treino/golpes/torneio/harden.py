"""Test the evolution offer, first two turns of Harden and SAVE/Continue."""

import argparse
import ctypes
import json
from pathlib import Path
import tempfile
from executar import EDITIONS, MON, PATCH, create, digest, hashes, seed_path, apply
from batalha import ACTION, FOE, USER, Run, Services, FIELD, visit, battle, fingerprint, party
from provas import end_without_catching

HARDEN = 106


def slots(pp):
    return (HARDEN, 0, 0, 0, pp, 0, 0, 0)


def fight(run):
    c = run.c
    assert visit(run, "Cerulean")
    battle(run, 150, "Cerulean")
    assert c.read16(USER) == 11 and c.read16(USER + 12) == HARDEN and c.read8(USER + 26) == 6
    # The foe can only use Splash, so nothing else can change the defense stage.
    for i in range(4):
        c.write16(FOE + 12 + i * 2, 150)
        c.write8(FOE + 37 + i, 30)
    log = []
    for turn in (1, 2):
        if turn == 2:
            c.write8(USER + 26, 12)
        start = c.read8(USER + 26)
        pp = c.read8(USER + 37)
        run.press(1, wait=50)
        run.press(1, wait=25)
        for _ in range(240):
            if c.read8(0x020002AC) == turn and fingerprint(run, (154, 126, 233, 151)) == ACTION:
                break
            c.frames(8, 0)
        else:
            raise AssertionError(("Fim do turno", turn, c.read8(0x020002AC)))
        changed = c.read8(USER + 26)
        remaining = c.read8(USER + 37)
        assert remaining == pp - 1 and changed == min(start + 1, 12)
        log.append(dict(defesa=[start, changed], pp=[pp, remaining]))
    assert end_without_catching(run, True) == 4
    return log


def recover(run, dest):
    # Only supply the payment and starting position. Use the party picker,
    # move list, confirmation and payment from the actual Two Island event.
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "menus"))
    from testar_menus import approach, buttons, stock, A, PARTY, TUTOR, TINY, finish

    svc = Services(run)
    assert party(svc) == (0,) * 8 and stock(svc)[2] == 0
    assert svc.native(0x0816869C, TINY, 2)
    before = stock(svc)
    approach(run, False)
    buttons(run, [A] * 8)
    assert svc.task(PARTY)
    buttons(run, [A, A])
    assert svc.task(TUTOR)
    first = run.c.read16(run.c.read32(0x02035BF4) + 16)
    assert first == HARDEN
    finish(run)
    after = stock(svc)
    assert before[2] == 2 and after == before[:2] + [0, before[3]]
    assert party(svc) == slots(30)
    saved = svc.save_and_continue(dest)
    assert party(svc) == slots(30) and stock(svc) == after
    return dict(oferta=first, cogumelos=[before[2], after[2]], save=saved)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("ed", choices=EDITIONS)
    p.add_argument("base", type=Path)
    p.add_argument("--rivais", action="store_true", help="Comparar com a base do #226")
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    c = ctypes.CDLL(str(args.lib.resolve()))
    c.image.restype = ctypes.c_void_p
    ed = args.ed
    args.dest.mkdir(exist_ok=True, parents=True)
    pack = PATCH / "rivais" if args.rivais else PATCH
    seed = seed_path(ed)
    log = dict(semente=digest(seed.read_bytes()), roms=hashes(ed, pack))
    name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
    source = (args.base / name).read_bytes()
    assert digest(source) == log["roms"]["base"]
    data = apply((pack / f"{ed}.bps").read_bytes(), source)
    assert digest(data) == log["roms"]["corrigida"]
    old = args.dest / f"antigo-{ed}.sav"
    with tempfile.TemporaryDirectory() as td:
        rom = Path(td) / name
        rom.write_bytes(source)
        run = Run(c, rom, seed, Path(td), FIELD)
        try:
            svc = Services(run)
            assert create(svc, 11, 100) == [0] * 8
            log["antigo"] = svc.save_and_continue(old)
            assert party(svc) == (0,) * 8
        finally:
            c.stop()
        rom.write_bytes(data)
        run = Run(c, rom, old, Path(td), FIELD)
        try:
            svc = Services(run)
            assert c.read8(c.read32(0x030052D0) + 30) & 7 == 2
            log["retomado"] = party(svc)
            assert log["retomado"] == (0,) * 8
            # Ask the evolution routine for the first offer and for the next one.
            assert svc.native(0x081CD098, MON, 1) == HARDEN
            assert svc.native(0x081CD098, MON, 0) == 0
            log["evolucao"] = party(svc)
            assert log["evolucao"] == slots(30)
            assert tuple(create(svc, 11, 100)) == slots(30)
            log["inicio"] = svc.save_and_continue(args.dest / f"inicio-{ed}.sav")
            assert party(svc) == slots(30)
            log["turnos"] = fight(run)
            assert party(svc) == slots(28)
            log["fim"] = svc.save_and_continue(args.dest / f"fim-{ed}.sav")
            assert party(svc) == slots(28)
        finally:
            c.stop()
        run = Run(c, rom, old, Path(td), FIELD)
        try:
            log["tutor"] = recover(run, args.dest / f"tutor-{ed}.sav")
        finally:
            c.stop()
    (args.dest / f"harden-{ed}.json").write_text(json.dumps(log, indent=2) + "\n")
    print(ed, log["turnos"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
