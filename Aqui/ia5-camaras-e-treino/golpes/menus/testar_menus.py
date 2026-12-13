"""Exercise the level-up and tutor menus from the same Gen 1–4 campaign save in mGBA."""

import argparse
from contextlib import contextmanager
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from batalha import ROOT, USER, FOE, FIELD, Run, Services, party
from provas import BATTLE, ACTION, fingerprint, place, transfer, walk

PACK = ROOT / "mods/hoenn/gen1-4-reaprendizado"
A, B, DOWN, UP = 1, 2, 128, 64
PARTY, REPLACE, TUTOR = 0x081B298D, 0x081E9F3D, 0x0819BB05
CANDY, HEART, TINY, BIG = 102, 152, 137, 138
ITEMS = (CANDY, HEART, TINY, BIG)
SWAMPERT = 0x020365CC
RESULT = 0x02001506
PICK = 0x02001516
LIST = (89, 359, 33, 45, 55)
CATEGORIES = (0, 0, 0, 2, 1)


@contextmanager
def play(core, rom, seed, folder):
    run = Run(core, rom, seed, folder, FIELD)
    try:
        assert core.read8(core.read32(0x030052D0) + 30) & 7 == 2  # FAST
        yield run
    finally:
        core.stop()


def buttons(run, keys, wait=112):
    for key in keys:
        run.press(key, wait=wait)


def menu(run, action):
    run.press(8, wait=95)
    c = run.c
    actions = [c.read8(0x0203AEA0 + i) for i in range(c.read8(0x0203AEAE))]
    buttons(run, [DOWN] * ((actions.index(action) - c.read8(0x0203AE9C)) % len(actions)), 33)
    run.press(A, wait=150)


def stock(svc):
    return [svc.native(0x08168450, i) for i in ITEMS]


def icon(c, category, tutor=False):
    # Inspect the active, visible category sprite, not the move database.
    sprites = []
    for i in range(64):
        s = 0x02039D50 + 68 * i
        if c.read8(s + 62) & 5 != 1:
            continue
        if c.read32(s + 20) == 0x09075640 and c.read32(s + 8) == 0x09075900:
            sprites.append((c.read16(s + 32), c.read16(s + 34), c.read8(s + 42), c.read16(s + 4) & 1023))
    x, y, tile = (66, 40, 12) if tutor else (48, 128, 272)
    assert sprites == [(x, y, category, tile + 4 * category)], sprites
    return sprites[0][2]


def check_mon(svc, moves, slot=0):
    addr = SWAMPERT + 100 * slot
    assert int.from_bytes(svc.block(addr, 0)[2][:2], "little") & 2047 == 260
    assert svc.c.read8(addr + 84) == 42
    assert struct.unpack("<4H4B", svc.block(addr, 1)[2]) == moves


def level(run, dest, original):
    c, svc = run.c, Services(run)
    assert party(svc) == original and c.read8(SWAMPERT + 84) == 37
    assert stock(svc) == [9, 0, 0, 0]
    menu(run, 2)  # BAG, third item
    buttons(run, [DOWN, DOWN, A], 60)
    run.press(A, wait=150)
    buttons(run, [A] * 22, 84)
    assert svc.task(0x081AEDBD)
    check_mon(svc, original)

    # Rewind only this offer to compare declining and accepting the same level.
    state = ctypes.create_string_buffer(c.state_size())
    assert c.get_state(state)
    buttons(run, [B, A, B, B])
    check_mon(svc, original)
    assert stock(svc) == [4, 0, 0, 0]
    assert c.put_state(state)
    run.press(A, wait=160)
    run.press(A, wait=90)
    assert svc.task(REPLACE)
    icons = []
    for index, category in enumerate((0, 1, 1, 0, 1)):
        if index:
            run.press(DOWN, wait=60)
        icons.append(icon(c, category))
    buttons(run, [UP] * 4, 60)
    buttons(run, [A] * 7, 90)
    buttons(run, [B] * 3, 140)
    learned = (330, *original[1:4], 10, *original[5:])
    check_mon(svc, learned)
    assert stock(svc) == [4, 0, 0, 0]
    digest = svc.save_and_continue(dest)
    check_mon(svc, learned)
    assert stock(svc) == [4, 0, 0, 0]
    return learned, dict(inicio=original, recusa=original, aceitou=learned, icones=icons, save=digest)


def approach(run, fallarbor):
    if fallarbor:
        outside, step, house, path, end = (0, 13), (1, 7), (5, 7), "UUR", (4, 5)
    else:
        outside, step, house, path, end = (37, 13), (33, 10), (65, 1), "URRR", (7, 6)
    place(run, outside, step)
    transfer(run, UP, house)
    walk(run, path)
    assert run.location() == house and run.position() == end
    run.press(UP, 2, 28)
    run.press(A, wait=90)


def enter(run, items, learned, slot=0, poor=False):
    svc = Services(run)
    check_mon(svc, learned)
    assert stock(svc) == [4, 0, 0, 0]
    if slot:
        # Move Swampert behind Paras via Pokémon > Switch.
        menu(run, 1)
        buttons(run, [DOWN, A, DOWN, A, UP], 60)
        buttons(run, [A, B, B], 160)
        check_mon(svc, learned, slot)
    for item, count in items.items():
        assert svc.native(0x0816869C, item, count)
    before = stock(svc)
    assert before == [4] + [items.get(i, 0) for i in ITEMS[1:]]
    approach(run, HEART in items)
    buttons(run, [A] * (6 if poor else 8))
    if poor:
        assert run.unlocked()
    elif HEART in items:
        assert run.c.read32(0x030017D8) == 0x082BB144  # PC picker
        buttons(run, [UP, UP, A, A])
    else:
        assert svc.task(PARTY)
        if slot:
            run.press(DOWN, wait=60)
    return before


def rejected(run, slot):
    buttons(run, [A, A])
    c = run.c
    assert c.read16(PICK) == slot and c.read16(RESULT) == 0
    assert c.read32(0x030017DC) == 0x0836F1CC  # return address of "no moves" message
    buttons(run, [A, A])
    assert Services(run).task(PARTY)


def inspect_list(run, slot):
    c, svc = run.c, Services(run)
    buttons(run, [A, A])
    assert c.read16(PICK) == slot and svc.task(TUTOR)
    ptr = c.read32(0x02035BF4)
    assert tuple(c.read16(ptr + 16 + 2 * i) for i in range(len(LIST))) == LIST
    icons = []
    for i, category in enumerate(CATEGORIES):
        if i:
            run.press(DOWN, wait=60)
        assert c.read16(0x02035BF8) + c.read16(0x02035BFA) == i
        icons.append(icon(c, category, True))
    buttons(run, [UP] * 4, 60)
    assert c.read32(0x02035BF8) == 0
    return icons


def finish(run):
    for _ in range(6):
        if run.unlocked():
            return
        run.press(A, wait=112)
    raise AssertionError("Tutor did not return control")


def negative(run, case, learned):
    slot = int(case == "cancelar-2")
    svc = Services(run)
    poor = case == "insuficiente"
    before = enter(run, {TINY: 1 if poor else 2}, learned, slot, poor)
    if not poor:
        if case in ("original", "sem-golpes"):
            if case == "sem-golpes":
                run.press(DOWN, wait=60)
            rejected(run, int(case == "sem-golpes"))
        else:
            inspect_list(run, slot)
            buttons(run, [B, A, A])
            assert svc.task(PARTY) and run.c.read16(RESULT) == 0
        run.press(B, wait=112)
        finish(run)
    check_mon(svc, learned, slot)
    assert stock(svc) == before
    return dict(bolsa=before, slot=None if poor else 1 if case == "sem-golpes" else slot)


def surf(run, expected):
    place(run, (76, 17), (4, 2))
    assert not run.c.read8(0x02001560) & 8
    run.press(32, 3, 30)
    for _ in range(9):
        run.press(A, wait=70)
        if run.c.read8(0x02001560) & 8 and run.unlocked():
            break
    run.c.frames(120, 0)
    assert run.c.read8(0x02001560) & 8 and run.position() == (3, 2) and run.unlocked()
    check_mon(Services(run), expected)


def teach(run, items, cost, learned, dest, choose_big=False):
    svc = Services(run)
    before = enter(run, items, learned)
    icons = inspect_list(run, 0)
    buttons(run, [A] * 6)
    assert svc.task(REPLACE)
    icon(run.c, 1)
    buttons(run, [A] * 6)
    assert run.c.read16(RESULT) == 1
    if len(items) == 2:
        run.press(A, wait=112)
        assert run.c.read32(0x030017D8) == 0x0836F1A8
        if choose_big:
            run.press(DOWN, wait=60)
        run.press(A, wait=112)
    finish(run)
    after = before.copy()
    after[ITEMS.index(cost)] -= 2 if cost == TINY else 1
    restored = (89, *learned[1:])
    check_mon(svc, restored)
    assert stock(svc) == after
    digest = svc.save_and_continue(dest)
    check_mon(svc, restored)
    assert stock(svc) == after
    surf(run, restored)
    return dict(antes=before, depois=after, golpes=restored, icones=icons, surf=True, save=digest)


def use_earthquake(run, dest, restored):
    # Reach a wild encounter by walking in Rusturf. No changes to RNG or battlers.
    c, svc = run.c, Services(run)
    check_mon(svc, restored)
    place(run, (24, 4), (31, 14))
    direction = 32
    for _ in range(400):
        if c.read32(0x030067D8) == BATTLE:
            break
        if not run.unlocked():
            run.press(B, wait=22)
            continue
        x, y = run.position()
        assert 29 <= x <= 31 and y == 14
        if x == 31:
            direction = 32
        if x == 29:
            direction = 16
        for _ in range(26):
            c.frames(1, direction)
            if run.position() != (x, y):
                break
        c.frames(20, 0)
    else:
        raise AssertionError("No encounter in Rusturf")
    for _ in range(90):
        if fingerprint(run, (154, 126, 233, 151)) == ACTION:
            break
        run.press(A, wait=50)
    else:
        raise AssertionError("No battle menu")
    assert c.read16(USER) == 260 and c.read16(USER + 12) == 89 and c.read8(USER + 37) == 10
    foe, ability = c.read16(FOE), c.read16(FOE + 32)
    hp, level = c.read16(FOE + 42), c.read8(FOE + 44)
    run.press(A, wait=50)
    run.press(A, wait=25)
    assert c.read16(0x02000298) == 89
    for _ in range(100):
        if run.unlocked() or fingerprint(run, (154, 126, 233, 151)) == ACTION:
            break
        run.press(B, wait=35)
    else:
        raise AssertionError("End of turn")
    remaining = c.read16(FOE + 42)
    if ability == 26:  # Levitate
        assert remaining == hp
    if not run.unlocked():
        buttons(run, [16, DOWN], 20)
        run.press(A, wait=140)
        for _ in range(30):
            if run.unlocked():
                break
            run.press(B, wait=45)
    assert run.unlocked() and run.location() == (24, 4)
    expected = (89, *restored[1:4], 8 if ability == 46 else 9, *restored[5:])
    check_mon(svc, expected)
    pos = run.position()
    digest = svc.save_and_continue(dest)
    check_mon(svc, expected)
    assert stock(svc) == [4, 0, 0, 0]
    return dict(
        inimigo=foe,
        nivel=level,
        habilidade=ability,
        hp=[hp, remaining],
        pp=[10, expected[4]],
        posicao=pos,
        golpes=expected,
        save=digest,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lib", type=Path)
    parser.add_argument("edition", choices=("Normal", "Hard"))
    parser.add_argument("original", type=Path)
    parser.add_argument("fixed", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fachadas", action="store_true", help="Testar o tutor junto com o #213")
    args = parser.parse_args()
    pack = PACK.parent / "gen1-4-fachadas-tutor" if args.fachadas else PACK
    core = ctypes.CDLL(str(args.lib.resolve()))
    core.image.restype = ctypes.c_void_p
    core.state_size.restype = ctypes.c_size_t
    ed = args.edition
    folder = args.out / ed
    folder.mkdir(exist_ok=True, parents=True)
    seed = ROOT / f"Aqui/provas-ia2-gen1-4/24-insignias/{ed.lower()}-24-insignias.sav"
    original = tuple(json.loads((HERE.parent / f"{ed}.json").read_bytes())["Surf"]["original"])
    manifest = json.loads((pack / "manifest.json").read_bytes())[ed]
    assert sha256(args.original.read_bytes()).hexdigest() == manifest["parent_sha256"]
    assert sha256(args.fixed.read_bytes()).hexdigest() == manifest["rom_sha256"]
    report = dict(**manifest, semente=sha256(seed.read_bytes()).hexdigest(), controles={}, tutores={})
    for key, rom in [("antes", args.original), ("depois", args.fixed)]:
        with play(core, rom, seed, folder) as run:
            learned, report[key] = level(run, folder / f"{key}.sav", original)
            print(ed, key, learned, flush=True)
    previous = folder / "antes.sav"
    for case in ["original", "insuficiente", "sem-golpes", "cancelar-1", "cancelar-2"]:
        with play(core, args.original if case == "original" else args.fixed, previous, folder) as run:
            report["controles"][case] = negative(run, case, learned)
            print(ed, case, flush=True)
    both = {TINY: 3, BIG: 2}
    for key, items, cost in [
        ("fallarbor", {HEART: 1}, HEART),
        ("pequenos", {TINY: 2}, TINY),
        ("grande", {BIG: 1}, BIG),
        ("escolher-pequenos", both, TINY),
        ("escolher-grande", both, BIG),
    ]:
        with play(core, args.fixed, previous, folder) as run:
            report["tutores"][key] = teach(run, items, cost, learned, folder / f"{key}.sav", cost == BIG)
            print(ed, key, flush=True)
    with play(core, args.fixed, folder / "pequenos.sav", folder) as run:
        restored = report["tutores"]["pequenos"]["golpes"]
        report["batalha"] = use_earthquake(run, folder / "rusturf.sav", restored)
        print(ed, report["batalha"], flush=True)
    (folder / f"{ed}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
