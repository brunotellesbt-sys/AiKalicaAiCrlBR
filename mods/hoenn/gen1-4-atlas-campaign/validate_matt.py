"""Replay the 22-badge battery and check Aqua Hideout cleanup in both story orders."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'porygon-prayer'))
from test_native import CONTEXT, Run

HIDEOUT = (24, 25)
HIDDEN, THEFT, ESCAPED, MATT, GYM = 0x39C, 0x61, 0x70, 0x51E, 0x4F6
FIELD, BATTLE, PARTY = 0x081A7A31, 0x080853FD, 0x081AAF35
SEED = ROOT / 'Aqui/ia6-kanto/provas-percurso/crise/esconderijo-sem-matt.sav'
SEED_SHA = 'f90eda4e739296f94e8a970ea9ee7ab3412a2e3986bbefcee0e3bd6abfb4e4a6'


def badges(run):
    return [sum(run.flag(start + i) for i in range(8)) for start in (0xB5D, 0x1AB0, 0x1040)]


def fight(run):
    run.press(32, 1, 24)
    run.press(1, wait=110)
    entered_battle = False
    for _ in range(650):
        callback = run.c.read32(0x030067D8)
        if callback == BATTLE:
            entered_battle = True
        if run.unlocked() and run.flag(ESCAPED):
            assert entered_battle and run.flag(MATT)
            return
        if callback == PARTY:
            run.press(2)
            if run.c.read32(0x030067D8) == PARTY:
                for button, wait in [(16, 16), (128, 18), (1, 35), (1, 130)]:
                    run.press(button, wait=wait)
        else:
            run.press(1, wait=65)
    raise AssertionError('Matt battle or submarine escape did not finish')


def fixture_flag(run, flag, value):
    address = run.c.read32(0x030052CC) + 0x1E30 + flag // 8
    mask = 1 << (flag % 8)
    current = run.c.read8(address)
    run.c.write8(address, current | mask if value else current & ~mask)


def gym_cleanup(run):
    # Replay just the six bytes at the gym victory's cleanup call site. Stop
    # before awarding any items or badges from the rest of the gym script.
    assert run.unlocked()
    ctx = run.c
    ctx.write32(CONTEXT, 0x100)
    for i in range(6):
        ctx.write8(CONTEXT + 16 + i, ctx.read8(0x082DA707 + i))
    ctx.write8(CONTEXT + 22, 2)  # end
    ctx.write32(CONTEXT + 8, CONTEXT + 16)
    ctx.write8(CONTEXT - 4, 1)
    ctx.write8(CONTEXT - 3, 0)
    ctx.frames(100, 0)
    assert run.unlocked()


def check(core, rom, out, before=False):
    assert sha256(SEED.read_bytes()).hexdigest() == SEED_SHA
    result = {'rom_sha256': sha256(rom.read_bytes()).hexdigest(), 'save_sha256': SEED_SHA}
    with TemporaryDirectory() as tmp:
        run = Run(core, rom, SEED, Path(tmp), FIELD)
        try:
            assert run.location() == HIDEOUT and run.position() == (24, 19)
            assert badges(run) == [6, 8, 8] and run.flag(GYM) and run.flag(THEFT)
            assert not run.flag(MATT) and not run.flag(ESCAPED)
            result['actors_on_continue'] = sorted(run.visible())
            if before:
                assert run.flag(HIDDEN) and 1 not in run.visible()
                run.press(1, wait=150)
                run.walk('left', 1)
                assert run.position() == (23, 19)
                return result
            assert not run.flag(HIDDEN) and {1, 4} <= run.visible()
            fight(run)
            assert run.flag(HIDDEN) and badges(run) == [6, 8, 8]
            result['after_battle_save_sha256'] = run.save_continue(out / 'depois-de-matt.sav')
            assert run.flag(MATT) and run.flag(ESCAPED) and run.flag(HIDDEN)
            run.warp(HIDEOUT, 24, 19)
            assert {1, 4}.isdisjoint(run.visible()) and badges(run) == [6, 8, 8]
            result['actors_on_revisit'] = sorted(run.visible())
        finally:
            core.stop()

    with TemporaryDirectory() as tmp:
        run = Run(core, rom, SEED, Path(tmp), FIELD)
        try:
            # Before the theft, the compatibility repair must respect hidden grunts.
            fixture_flag(run, HIDDEN, True)
            fixture_flag(run, THEFT, False)
            run.warp(HIDEOUT, 24, 19)
            assert run.flag(HIDDEN) and 1 not in run.visible()
            fixture_flag(run, THEFT, True)
            run.warp(HIDEOUT, 24, 19)
            assert not run.flag(HIDDEN) and 1 in run.visible()
            gym_cleanup(run)
            assert not run.flag(HIDDEN)
            # Exercise the original battle before the gym cleanup, using a copy.
            fixture_flag(run, GYM, False)
            fixture_flag(run, 0xB63, False)  # seventh Hoenn badge
            fight(run)
            assert not run.flag(HIDDEN)
            run.warp(HIDEOUT, 24, 19)
            assert 4 not in run.visible() and run.flag(ESCAPED) and not run.flag(HIDDEN)
            fixture_flag(run, GYM, True)
            gym_cleanup(run)
            assert run.flag(HIDDEN)
            run.warp(HIDEOUT, 24, 19)
            assert {1, 4}.isdisjoint(run.visible())
            result['gym_before_escape_keeps_grunts'] = True
            result['gym_after_escape_hides_grunts'] = True
            result['before_theft_preserves_hidden_flag'] = True
        finally:
            core.stop()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('rom', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--before', action='store_true', help='reproduce the historical block')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    result = check(core, args.rom.resolve(), args.output.resolve(), args.before)
    (args.output / 'matt.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
