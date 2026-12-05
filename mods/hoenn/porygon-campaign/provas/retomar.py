"""Repeat the four legacy-save checks on one authenticated integrated ROM."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HOENN = HERE.parents[1]
sys.path.insert(0, str(HOENN / 'porygon-prayer'))
from test_native import CENTER, HALL, Run


def state(run):
    return dict(mapa=list(run.location()), xy=list(run.position()), capitulo=run.var(0x4083),
                avatar=run.var(0x405f), arceus=run.flag(0x1b32))


def replay(core, rom, work, case, record):
    seed = HOENN.parents[1] / record['arquivo']
    if hashlib.sha256(seed.read_bytes()).hexdigest() != record['save_sha256']:
        raise ValueError(f'Bateria divergente: {seed}')
    run = Run(core, rom, seed, work, field_callback=0x081A7A31)
    try:
        assert state(run) == record['antes']
        if case == 'legadoteclas':
            run.walk('left', 1)
            run.interact('up', 7)
            run.walk('right', 2)
            run.interact('up', 8)
            assert run.location() == CENTER and {5, 6} <= run.visible() and 7 not in run.visible()
            run.save_continue(work / 'epilogo.sav')
        elif case == 'legadoepilogo':
            run.warp(HALL, 11, 9)
            assert 6 in run.visible()
            run.interact('up', 8)
        elif case in ('pwt', 'cela-red'):
            if case == 'pwt':
                assert run.flag(0x1d0)
            run.walk('left', 1)
        else:
            raise ValueError(f'Caso desconhecido: {case}')
        assert state(run) == record['depois']
    finally:
        core.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('rom', type=Path)
    args = parser.parse_args()
    digest = hashlib.sha256(args.rom.read_bytes()).hexdigest()
    editions = json.loads((HOENN / 'gen1-4-joint/validation.json').read_bytes())['editions']
    edition = next((e for e, row in editions.items() if row['rom_sha256'] == digest), None)
    if edition is None:
        parser.error('A ROM deve corresponder à campanha integrada Normal ou Hard')
    cases = json.loads((HERE / 'resultados.json').read_bytes())[edition]['saves_anteriores']
    core = ctypes.CDLL(str(args.library.resolve()))
    core.image.restype = ctypes.c_void_p
    for name, data in cases.items():
        with tempfile.TemporaryDirectory() as temp:
            replay(core, args.rom.resolve(), Path(temp), name, data)
        print(edition, name, 'OK', flush=True)
