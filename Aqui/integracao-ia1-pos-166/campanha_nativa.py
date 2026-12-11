"""Exercise the rival, Porygon and their independent save records, plus both item counters."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import struct
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'mods/hoenn/porygon-prayer'), str(ROOT / 'mods/hoenn/gen1-4-dewford-training'),
                str(ROOT / 'tools/hoenn')]
from build_gen1_4_third_rival import SITES
from build_gen1_4_good_rod import GOOD_ROD, FUCHSIA_GIFT, ROUTE118_GIFT
from test_counter import CounterTest, PARTY as PLAYER_PARTY
from test_native import Run, CENTER, HALL

FIELD, BATTLE, PARTY = 0x081a7a31, 0x080853fd, 0x081aaf35
SEEDS = ROOT / 'Aqui/ia6-kanto/saves'


def circuit(run):
    return run.c.read16(run.c.read32(0x030052d0) + 0x9a)


def prepare_lead(core):
    # This fixture isolates the victory callback from damage rolls and PP.
    pid = core.read32(PLAYER_PARTY) & 0xffffffff
    key = (pid ^ core.read32(PLAYER_PARTY + 4)) & 0xffffffff
    data = bytearray().join(struct.pack('<I', (core.read32(PLAYER_PARTY + 32 + i) ^ key) & 0xffffffff)
                            for i in range(0, 48, 4))
    assert sum(struct.unpack('<24H', data)) % 65536 == core.read16(PLAYER_PARTY + 28)
    attacks = core.read8(0x08aaee30 + 24 + pid % 24) * 12
    struct.pack_into('<4H4B', data, attacks, 1, 1, 1, 1, 35, 35, 35, 35)
    for i in range(0, 48, 4):
        core.write32(PLAYER_PARTY + 32 + i, struct.unpack_from('<I', data, i)[0] ^ key)
    core.write16(PLAYER_PARTY + 28, sum(struct.unpack('<24H', data)) % 65536)
    core.write32(PLAYER_PARTY + 80, 0)
    for i in range(86, 100, 2):
        core.write16(PLAYER_PARTY + i, 3000)


def win(run, site):
    prepare_lead(run.c)
    _, packed, actor, footing, _ = SITES[site]
    run.warp(divmod(packed, 256), *footing)
    delta = tuple(a - b for a, b in zip(actor, footing))
    run.press({(-1, 0): 32, (1, 0): 16, (0, -1): 64, (0, 1): 128}[delta], 1, 18)
    run.press(1)
    trainer = None
    for _ in range(600):
        callback = run.c.read32(0x030067d8)
        if callback == BATTLE:
            trainer = run.c.read16(0x0200081a)
            assert 1300 <= trainer < 1316, trainer
        if trainer is not None and run.unlocked():
            return trainer
        if callback == PARTY:
            run.press(2)
            if run.c.read32(0x030067d8) == PARTY:
                for button in (16, 128, 1, 1):
                    run.press(button)
        else:
            run.press(1, wait=65)
    raise AssertionError(('rival', site, trainer, run.location(), run.var(0x4083), circuit(run)))


def check(core, rom, edition, historical, export_legacy=None, legacy=None):
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        if legacy:
            run = Run(core, rom, legacy, folder, FIELD)
            try:
                assert circuit(run) == 0x6d41 and run.var(0x4083) == 0
                run.save_continue(folder / 'legado-convertido.sav')
                assert circuit(run) == 0x6d41 and run.var(0x4083) == 0
            finally:
                core.stop()
        save = SEEDS / 'normal-creation-antes-de-arceus.sav'
        run = Run(core, rom, save, folder, FIELD)
        try:
            assert run.var(0x40fe) == 7 and run.var(0x4083) == 0
            run.warp(CENTER, 9, 4)
            run.interact('up', 1)
            before = run.var(0x4083)
            wins = []
            for site in range(4):
                opponent = win(run, site)
                after = run.var(0x4083)
                if historical:
                    assert site == 0 and before == 1 and after == 0x6d41
                    if export_legacy:
                        run.save_continue(export_legacy)
                    return dict(rom_sha256=sha256(rom.read_bytes()).hexdigest(), porygon_antes=before,
                                porygon_depois=after, treinador=opponent)
                wanted = 0x6d40 | ((1 << (site + 1)) - 1)
                assert after == before and circuit(run) == wanted, (site, after, circuit(run))
                wins.append([site, opponent, wanted])
            run.save_continue(folder / 'apos-quatro.sav')
            assert run.var(0x4083) == 1 and circuit(run) == 0x6d4f
            run.warp(HALL, 13, 17)
            assert 1 in run.visible()
            run.interact('up', 2)
            run.save_continue(folder / 'apos-porygon.sav')
            assert run.var(0x4083) == 2 and circuit(run) == 0x6d4f
        finally:
            core.stop()
        run = Run(core, rom, SEEDS / 'normal-pallet.sav', folder, FIELD)
        try:
            run.warp((38, 0), 2, 5)
            bag = CounterTest(run)

            def rods():
                return sum(q for p in range(5) for i, q in bag.slots(p) if i == GOOD_ROD)

            assert rods() == 0 and not run.flag(FUCHSIA_GIFT) and not run.flag(ROUTE118_GIFT)
            run.press(64, 1, 18)
            for _ in range(70):
                run.press(1)
                if run.unlocked() and rods() == 1:
                    break
            assert rods() == 1 and run.flag(FUCHSIA_GIFT) and run.flag(ROUTE118_GIFT)
            run.save_continue(folder / 'vara.sav')
            assert rods() == 1 and run.flag(FUCHSIA_GIFT) and run.flag(ROUTE118_GIFT)
        finally:
            core.stop()
        runs = {}
        for seed, name in ((f'24-insignias/{edition.lower()}-24-insignias.sav', 'balcao'),
                           (f'frontier-campanha/{edition.lower()}-chegada-dewford.sav', 'porto')):
            save = ROOT / 'Aqui/provas-ia2-gen1-4' / seed
            run = Run(core, rom, save, folder, FIELD)
            try:
                case = CounterTest(run)
                runs[name] = case.run_case(folder) if name == 'balcao' else case.from_harbor()
            finally:
                core.stop()
    return dict(rom_sha256=sha256(rom.read_bytes()).hexdigest(), vitorias=wins, porygon_depois_do_continue=2,
                good_rod_depois_do_continue=1, dewford=runs,
                save_174_recuperado=sha256(legacy.read_bytes()).hexdigest() if legacy else None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=['Normal', 'Hard'])
    for name in ('library', 'rom', 'report'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--historica', action='store_true')
    parser.add_argument('--exportar-legado', type=Path)
    parser.add_argument('--legado', type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    args.report.write_text(json.dumps(check(core, args.rom, args.edition, args.historica, args.exportar_legado, args.legado), indent=2) + '\n')
