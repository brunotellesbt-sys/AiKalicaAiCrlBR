"""Switch all five appliances using the Bag, check the four party slots, SAVE and cold Continue."""

import argparse
import ctypes
import json
from pathlib import Path
import sys
import tempfile

from nativo import HERE, ROOT, EDITIONS, APPLIANCES, DB, Services, digest

sys.path.insert(0, str(HERE.parent / "menus"))
from testar_menus import A, B, DOWN, UP, PARTY, REPLACE, buttons, menu, play
from aprender import MON
from batalha import party
from test_counter import BAG

CATALOG = 694
SELECT = 0x081B272D
BAG_INPUT = 0x0816CD2D
INITIAL = (84, 109, 268, 486)
BASE = 479
PP = {int(k): v["pp"] for k, v in json.loads(DB.read_bytes())["moves"].items()}


def prepare(svc):
    # Only the initial mon, party count and catalog are fixtures.
    svc.native(0x081C6FB8, MON)
    svc.c.write8(0x020365C4, 0)
    assert svc.native(0x0820EAA0, BASE, 20, 0) == 0
    assert not svc.native(0x08168450, CATALOG)
    assert svc.native(0x0816869C, CATALOG, 1)


def confirm(svc, sid, known):
    assert int.from_bytes(svc.block(MON, 0)[2][:2], "little") & 2047 == sid
    assert svc.c.read8(MON + 84) == 20
    actual = party(svc)
    assert actual == known + tuple(PP[m] for m in known), (sid, actual, known)
    assert [(i, q) for i, q in svc.slots(4) if i == CATALOG] == [(CATALOG, 1)]
    return actual


def open_catalog(run, svc):
    menu(run, 2)
    c = run.c
    for _ in range(5):
        if c.read8(BAG + 5) == 4:
            break
        svc.key(16)
    assert c.read8(BAG + 5) == 4
    target = next(i for i, (item, count) in enumerate(svc.slots(4)) if item == CATALOG and count)
    delta = target - c.read16(BAG + 16) - c.read16(BAG + 26)
    svc.key(DOWN if delta >= 0 else UP, abs(delta))
    buttons(run, [A])
    assert c.read16(0x02006BC4) == CATALOG
    buttons(run, [A])
    assert svc.task(PARTY)
    buttons(run, [A])
    assert svc.task(SELECT)


def close_catalog(run, svc):
    for _ in range(9):
        if svc.task(BAG_INPUT):
            break
        buttons(run, [A])
    assert svc.task(BAG_INPUT)
    buttons(run, [B, B])
    assert run.unlocked()


def visit(run, folder):
    svc = Services(run)
    prepare(svc)
    confirm(svc, BASE, INITIAL)
    open_catalog(run, svc)
    buttons(run, [B])
    # Cancel at the appliance picker before selecting a form.
    for _ in range(4):
        if svc.task(BAG_INPUT):
            break
        buttons(run, [B])
    assert svc.task(BAG_INPUT)
    close_catalog(run, svc)
    cancelled = confirm(svc, BASE, INITIAL)
    stages = []
    for index, sid in enumerate([*APPLIANCES, BASE]):
        open_catalog(run, svc)
        buttons(run, [DOWN] * (index + 1 if sid != BASE else 0), 50)
        buttons(run, [A])
        move = APPLIANCES.get(sid, 84)
        if index == 0:
            # All four slots are occupied. Confirm the offer and replace Thunder Shock.
            buttons(run, [A] * 4)
            assert svc.task(0x081AEDBD)
            buttons(run, [A, A])
            assert svc.task(REPLACE)
            buttons(run, [A])
            expected = (move, *INITIAL[1:])
        else:
            expected = (*INITIAL[1:], move)
        close_catalog(run, svc)
        learned = confirm(svc, sid, expected)
        position = (*run.position(), *run.location())
        battery = svc.save_and_continue(folder / f"{sid}.sav")
        assert learned == confirm(svc, sid, expected)
        stages.append(dict(id=sid, golpes=learned, local=position, save=battery))
        print(folder.name, sid, learned, flush=True)
    return dict(cancelamento=cancelled, trocas=stages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", type=Path)
    parser.add_argument("edition", choices=EDITIONS)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    ed = args.edition
    rom = args.folder / f"{ed}.gba"
    sha = digest(rom.read_bytes())
    assert sha == json.loads((HERE / "bases.json").read_bytes())[ed]["rom"]
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    core = ctypes.CDLL(str(args.core.resolve()))
    core.image.restype = ctypes.c_void_p
    out = args.folder / ed
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td, play(core, rom, seed, Path(td)) as run:
        result = visit(run, out)
    report = dict(rom=sha, semente=digest(seed.read_bytes()), **result)
    (args.folder / f"rotom-{ed}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
