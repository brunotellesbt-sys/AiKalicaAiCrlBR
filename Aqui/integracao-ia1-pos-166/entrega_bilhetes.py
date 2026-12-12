"""Open #188 batteries on the ticket release, including full pockets and the end of Galactic."""
import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Aqui/ia5-camaras-e-treino/bilhetes'))
from bilhetes import (EON, FIELD, V11, Run, Services, apply, bag, collect, digest, face,
                      fill, finish, gift_state, oldale, place, restore)

sys.path.insert(0, str(ROOT / 'Aqui/provas-gen1-4/ia4/deoxys'))
from verificar import PATCH, PERMIT, talk

POCKETS = 0x02006B74
KEY_ITEMS = POCKETS + 4 * 8
REWARDS = (792, 794, 793)
PENDING = dict(pendente=1, autorizado=False, quantidade=0)
RECEIVED = dict(pendente=0, autorizado=True, quantidade=1)
LOST = dict(pendente=0, autorizado=True, quantidade=0)


def free_slot(run, pocket):
    count = run.c.read16(pocket + 4) & 1023
    addr = run.c.read32(pocket)
    assert count in (96, 620)
    assert all(run.c.read16(addr + 4 * i) for i in range(count))
    # Release exactly one artificial duplicate. The native writer encrypts the quantity.
    slot = next(i for i in reversed(range(1, count))
                if run.c.read16(addr + 4 * i) == run.c.read16(addr))
    Services(run).native(0x08167760, pocket, slot, 0)
    assert run.c.read16(addr + 4 * slot) == 0


def oldale_upgrade(core, old, current, seed, folder, case):
    run = Run(core, old, seed, folder, FIELD)
    battery = folder / '188.sav'
    try:
        oldale(run)
        if case == 'consumido_sem_item':
            original = fill(run, EON)
            assert not collect(run)
            restore(run, original)
            expected = LOST
        elif case == 'recebido':
            assert not collect(run)
            expected = RECEIVED
        else:
            assert case == 'pendente'
            fill(run, EON)
            expected = PENDING
        initial = Services(run).save_and_continue(battery)
        assert gift_state(run) == expected
    finally:
        core.stop()
    run = Run(core, current, battery, folder, FIELD)
    try:
        svc = Services(run)
        assert run.var(0x40DC) == 11 and gift_state(run) == expected
        report = dict(save_188=initial, inicio=gift_state(run))
        if expected == PENDING:
            assert 4 in run.visible() and collect(run) and gift_state(run) == PENDING
            report['bolso_cheio'] = svc.save_and_continue(folder / 'full.sav')
            assert not svc.native(0x08167F60, EON, 1)
            assert gift_state(run) == PENDING and collect(run) and gift_state(run) == PENDING
            free_slot(run, KEY_ITEMS)
            assert svc.native(0x08167F60, EON, 1) and not collect(run)
            expected = RECEIVED
        if 4 in run.visible():
            collect(run)
        assert gift_state(run) == expected
        report['save_final'] = svc.save_and_continue(folder / 'after.sav')
        assert gift_state(run) == expected
        report['final'] = gift_state(run)
        return report
    finally:
        core.stop()


def count_badges(run):
    return [sum(run.flag(b + i) for i in range(8)) for b in (0xB5D, 0x1AB0, 0x1040)]


def galactic(core, rom, seed, folder, completed):
    run = Run(core, rom, seed, folder, FIELD)
    try:
        svc = Services(run)
        assert run.location() == (83, 21) and run.var(0x40FE) == (7 if completed else 0)
        if not completed:
            # Skip only the finale fights. From Giratina onwards let Cyrus's script advance the state.
            svc.native(0x0811E534, 0x40FE, 4)
            place(run, (83, 21), (15, 11))
            c = run.c
            base = c.read32(POCKETS)
            assert c.read16(POCKETS + 4) & 1023 == 620
            assert c.read16(base) and not any(c.read16(base + 4 * i) for i in range(617, 620))
            for i in range(620):
                if not c.read16(base + 4 * i):
                    c.write32(base + 4 * i, c.read32(base))
        steps = []
        for stage in ((7,) if completed else (4, 5, 6, 7)):
            if not completed:
                if stage > 4:
                    free_slot(run, POCKETS)
                face(run, 64)
                finish(run)
            assert run.var(0x40FE) == stage, (stage, run.var(0x40FE))
            saved = svc.save_and_continue(folder / f'reward-{stage}.sav')
            counts = [svc.native(0x08168450, item) for item in REWARDS]
            assert counts == [int(i < stage - 4) for i in range(3)], (stage, counts)
            assert run.var(0x40FE) == stage and run.var(0x40DC) == 11
            assert (1 not in run.visible()) == (stage == 7)
            assert not bag(run)['Aurora'] and not run.flag(0xBCB)
            cyrus = 1 in run.visible()
            # Visit Mossdeep on a copy, then reload Cyrus to claim the next reward.
            assert count_badges(run) == [6, 8, 8]
            place(run, (14, 9), (2, 3))
            talk(run)
            early = bag(run)['Aurora']
            assert not early and not run.flag(PERMIT)
            # The historical crew saves have two missing Hoenn badges and all eight extras.
            # Exercise the exact minimum on a disposable branch of each saved stage.
            for i in range(8):
                svc.native(0x0811E630, 0xB5D + i)
                svc.native(0x0811E848, 0x1040 + i)
            badges = count_badges(run)
            assert badges == [8, 8, 0], badges
            talk(run)
            ticket = bag(run)['Aurora']
            assert ticket == int(stage == 7) and run.flag(PERMIT) == bool(ticket), (stage, ticket, badges)
            if ticket:
                talk(run)
                svc.save_and_continue(folder / 'aurora.sav')
                assert bag(run)['Aurora'] == 1 and run.flag(PERMIT)
            steps.append(dict(etapa=stage, itens=counts, cyrus=cyrus, save=saved,
                              sem_duas_de_hoenn=early, insignias=badges, aurora=ticket))
            if stage < 7:
                core.stop()
                run.boot(folder / f'reward-{stage}.sav')
        return dict(origem=digest(seed), etapas=steps)
    finally:
        core.stop()


def check(edition, parent, bridge, folder):
    ref = json.loads((PATCH / 'manifest.json').read_bytes())[edition]
    source = json.loads((V11 / 'validation.json').read_bytes())[edition]
    assert digest(parent) == ref['parent'] == source['rom_sha256']
    patch = PATCH / f'Pokemon-Journey-Gen1-4-{edition}.bps'
    assert digest(patch) == ref['bps']
    rom = folder / 'ticket.gba'
    rom.write_bytes(apply(patch.read_bytes(), parent.read_bytes()))
    assert digest(rom) == ref['target']
    core = ctypes.CDLL(str(bridge))
    core.image.restype = ctypes.c_void_p
    fixtures = ROOT / 'Aqui/provas-ia2-gen1-4'
    seed = fixtures / f'24-insignias/{edition.lower()}-24-insignias.sav'
    tickets = {case: oldale_upgrade(core, parent, rom, seed, folder, case)
               for case in ('pendente', 'recebido', 'consumido_sem_item')}
    stages = {case: galactic(core, rom, fixtures / f'galactic-final/{edition.lower()}-{case}.sav',
                             folder, case == 'galactic-concluida')
              for case in ('19-recrutas', 'galactic-concluida')}
    return dict(rom_sha256=digest(rom), origem=digest(parent), oldale=tickets, galactic=stages)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', choices=('Normal', 'Hard'))
    for key in ('parent188', 'bridge', 'report'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    with TemporaryDirectory() as tmp:
        results = check(args.edition, args.parent188.resolve(), args.bridge.resolve(), Path(tmp))
    args.report.write_text(json.dumps(results, indent=2) + '\n')
