"""Replay the new batteries after a second cold start, including both sides of Surf."""
import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'water-path'))
from percursos import Campaign, FIELD, Trip, bridge
from water_path_saves import ARCHIVE_HASH, CASES, EDITIONS, WATER, digest


def cross(core, rom, symbols, battery, folder, origin):
    folder.mkdir(parents=True)
    sea = origin in WATER
    x, y = (15, 8) if origin[0] <= 17 else (18, 19)
    with TemporaryDirectory() as tmp:
        try:
            game = Trip(core, rom, battery, Path(tmp), FIELD)
            game.out, game.buttons, game.track, game.table = folder, [], [], symbols
            mode = game.observe('continue')
            assert game.position() == origin and mode == (8 if sea else 1)
            if sea:
                game.move('L', 'agua')
                assert game.track[-1]['mode'] == 8 and game.track[-1]['word'] == 0x112a
                game.move('L', 'desembarque')
            else:
                game.move('D' if origin[1] < y else 'U', 'margem')
            assert game.position() == (x, y) and game.track[-1]['mode'] == 1
            assert game.track[-1]['word'] == (0x3011 if x == 15 else 0x3009)
            game.press(16, 60, 42)
            assert game.observe('bloqueio') == 1 and game.position() == (x, y)
            game.move('S', 'surf')
            assert game.track[-1]['word'] == 0x112a and game.track[-1]['mode'] == 8
            if sea:
                game.move('R', 'regresso')
            else:
                game.move('L', 'desembarque')
                assert game.track[-1]['mode'] == 1 and game.position() == (x, y)
                game.move('U' if origin[1] < y else 'D', 'regresso')
            assert game.position() == origin and game.track[-1]['mode'] == mode
            return dict(source=digest(battery.read_bytes()), track=game.track, inputs=game.buttons)
        finally:
            core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('library', 'roms', 'reopened', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    core = bridge(args.library)
    core.read32.restype = ctypes.c_uint32
    report = json.loads((args.reopened/'resumo.json').read_bytes())
    assert report['shore'] == 248 and report['archive'] == ARCHIVE_HASH and report['failures'] == 0
    for ed in EDITIONS:
        rom = (args.roms/f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
        symbols = Campaign(rom).symbols()
        edition = report['editions'][ed]
        assert digest(rom.read_bytes()) == edition['rom']
        rows = {}
        for name, (start, point, _) in CASES.items():
            for label, pos in (('continue', point), ('retorno', start)):
                key = f'{name}/{label}'
                battery = args.reopened/ed/key/'novo.sav'
                assert digest(battery.read_bytes()) == edition['cases'][key]['save']
                rows[key] = cross(core, rom, symbols, battery, args.output/ed/key, pos)
                print(ed, key, pos, flush=True)
        result = dict(rom=edition['rom'], edition=ed, cases=rows)
        (args.output/ed/'registro.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    main()
