"""Knock out Mewtwo, play the Kanto League from the Indigo gate and revisit both encounters."""

import argparse
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

from provas import (
    ACTION,
    BATTLE,
    DEX,
    FIELD,
    ROOT,
    Run,
    Services,
    battle,
    end_without_catching,
    fingerprint,
    place,
    transfer,
    visit,
    walk,
)

KANTO_TITLE = 0x1AB8
DEFEATED = 0x1A38
SAVE_COUNTER = 0x03006D0C
HALL = (35, 80)


def duel(run, room):
    c = run.c
    player = 0x020003D4
    turns = []
    for _ in range(700):
        if c.read32(0x030067D8) == BATTLE:
            if fingerprint(run, (154, 126, 233, 151)) != ACTION:
                run.press(2, wait=35)
                continue
            turns.append(c.read16(0x02000460))
            assert len(turns) < 32, (room, turns)
            # Boost the ally and replenish Ice Beam only in battle.
            assert c.read16(player + 14) == 58
            for off in (2, 6, 8):
                c.write16(player + off, 1300)
            c.write8(player + 0x26, 10)
            run.press(1, wait=30)
            if c.read8(0x02000364) == 0:
                run.press(16, wait=18)
            assert c.read8(0x02000364) == 1
            run.press(1, wait=140)
        elif turns and (run.unlocked() or run.location() == HALL):
            outcome = c.read8(0x02000148)
            assert outcome == 1, (room, turns, outcome, run.location())
            return dict(sala=room, adversario_por_turno=turns, resultado=outcome)
        else:
            run.press(1, wait=56)
    raise AssertionError((room, turns, run.location(), run.position()))


def league(run):
    c = run.c
    counter = c.read32(SAVE_COUNTER)
    results = []
    place(run, (47, 0), (4, 3))
    run.walk("up", 1)
    for room in range(75, 80):
        transfer(run, 64, (35, room))
        if room < 79:
            # The walk into Lance's room continues well beyond the transition.
            for _ in range(75):
                if run.unlocked():
                    break
                c.frames(16, 0)
            assert run.unlocked() and run.position()[0] == 6, (run.position(), room)
            target = 9 if room == 78 else 6
            run.walk("up", run.position()[1] - target)
            assert run.position() == (6, target)
            run.press(64, 2, 22)
            run.press(1, wait=110)
        results.append(duel(run, room))
        if room < 79:
            Services(run).native(0x0820E47C)
            walk(run, "LUUUR")
    assert run.location() == HALL
    for _ in range(140):
        if run.flag(KANTO_TITLE) and c.read32(SAVE_COUNTER) != counter:
            c.frames(600, 0)
            return results
        run.press(1, wait=75)
    raise AssertionError(
        ("Hall da Fama", run.location(), run.flag(KANTO_TITLE), counter, c.read32(SAVE_COUNTER))
    )


def check(c, rom, seed, folder):
    run = Run(c, rom, seed, folder, field_callback=FIELD)
    svc = Services(run)
    try:
        assert not run.flag(KANTO_TITLE) and not run.flag(DEFEATED)
        assert not svc.native(DEX, 150, 1)
        svc.native(0x0820E47C)
        assert visit(run, "Cerulean")
        battle(run, 150, "Cerulean")
        ko = end_without_catching(run, False)
        assert run.flag(DEFEATED) and not svc.native(DEX, 150, 1)
        svc.native(0x0820E47C)
        rooms = league(run)
        save = folder / "campeao.sav"
        assert c.export_save(os.fsencode(save))
        c.stop()
        run.boot(save)
        after = run.location()
        assert run.flag(KANTO_TITLE) and not svc.native(DEX, 150, 1)
        defeated = run.flag(DEFEATED)
        appeared = visit(run, "Cerulean")
        assert defeated and not appeared, (defeated, appeared)
        assert visit(run, "Genesis-Mewtwo")
        battle(run, 150, "Genesis-Mewtwo")
        return dict(
            rom=sha256(rom.read_bytes()).hexdigest(),
            origem=sha256(seed.read_bytes()).hexdigest(),
            nocaute=ko,
            titulo_kanto_antes=False,
            batalhas=rooms,
            save_hall=sha256(save.read_bytes()).hexdigest(),
            mapa_continue=after,
            titulo_kanto_depois=True,
            derrota_mewtwo_persistiu=defeated,
            visivel_cerulean=appeared,
            batalha_genesis=c.read16(0x02000460),
        )
    finally:
        c.stop()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("edition", choices=["Normal", "Hard"])
    for key in ("candidate", "bridge", "output"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{a.edition.lower()}-24-insignias.sav"
    expected = json.loads(Path(__file__).with_name(a.edition + ".json").read_bytes())
    assert sha256(a.candidate.read_bytes()).hexdigest() == expected["rom"]
    assert sha256(seed.read_bytes()).hexdigest() == expected["save_origem"]
    c = ctypes.CDLL(str(a.bridge.resolve()))
    c.image.restype = ctypes.c_void_p
    with tempfile.TemporaryDirectory() as tmp:
        report = check(c, a.candidate, seed, Path(tmp))
    a.output.write_text(json.dumps(report, indent=2) + "\n")
