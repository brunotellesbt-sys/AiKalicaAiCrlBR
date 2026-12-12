"""Replay a stranded #187 battery and Flannery's gym on the combined Gen 1–4 build."""

import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
IA4 = ROOT / 'Aqui/provas-gen1-4/ia4'
sys.path.insert(0, str(IA4 / 'ginasios'))
from revisao import Run, unlock
from flannery import journey
sys.path.insert(0, str(IA4 / 'deoxys'))
from verificar import boot


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tower(core, rom, edition, tmp):
    save = tmp / 'patamar.sav'
    with ZipFile(ROOT / f'Aqui/ia6-kanto/interiores/{edition}.zip') as archive:
        original = archive.read('torre/base/antes/jogo.sav')
        proof = json.loads(archive.read('torre/recovery/antigo/resultado.json'))
    assert sha(original) == proof['input']
    save.write_bytes(original)
    load = boot(core, rom, save, tmp)
    route = {}
    with load(save) as (run, svc):
        def check(step, group, room, x, y):
            point = [*run.location(), *run.position()]
            assert point == [group, room, x, y], (step, point)
            assert run.unlocked() and run.var(0x40dc) == 11
            route[step] = point

        check('old', 35, 88, 21, 9)
        run.walk('down', 1)
        check('free', 35, 88, 21, 10)
        run.walk('up', 1)
        run.press(16, 14, 440)
        check('workshop', 84, 2, 8, 10)
        run.walk('up', 1)
        svc.save_and_continue(tmp / 'workshop.sav')
        check('continue_inside', 84, 2, 8, 9)
        run.walk('down', 1)
        run.press(128, 14, 420)
        check('back', 35, 88, 21, 9)
        run.walk('down', 2)
        run.walk('left', 3)
        run.walk('up', 2)
        run.press(16, 14, 400)
        check('second', 35, 89, 18, 10)
        run.press(16, 14, 400)
        check('first', 35, 88, 18, 9)
        run.walk('down', 2)
        run.walk('left', 7)
        run.walk('down', 7)
        check('door', 35, 88, 11, 18)
        run.press(128, 16, 500)
        check('outside', 37, 4, 18, 7)
        svc.save_and_continue(tmp / 'city.sav')
        check('continue_outside', 37, 4, 18, 7)
    return dict(save_sha256=sha(original), route=route)


def gym(core, rom, edition, tmp):
    save = ROOT / f'Aqui/provas-ia2-gen1-4/24-insignias/{edition.lower()}-24-insignias.sav'
    args = SimpleNamespace(edition=edition, save=save, output=tmp, rom=rom)
    circuit, trainers = unlock(args, core)
    run = Run(core, rom, circuit, tmp, 0x081A7A31)
    try:
        result = journey(run, tmp, tmp)
        return dict(save_sha256=sha(save.read_bytes()), trainers=trainers, **result)
    finally:
        core.stop()


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('games', type=Path)
    parser.add_argument('bridge', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    core = ctypes.CDLL(str(args.bridge.resolve()))
    core.image.restype = ctypes.c_void_p
    results = {}
    for edition in ('Normal', 'Hard'):
        rom = args.games.resolve() / f'Pokemon-Journey-Gen1-4-{edition}.gba'
        with TemporaryDirectory() as folder:
            tmp = Path(folder)
            results[edition] = dict(rom_sha256=sha(rom.read_bytes()),
                                    lavender=tower(core, rom, edition, tmp),
                                    lavaridge=gym(core, rom, edition, tmp))
    args.output.write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
