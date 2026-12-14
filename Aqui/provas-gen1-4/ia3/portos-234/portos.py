"""Leave the legacy lodge, enter the active terminal and return after a cold Continue."""
import argparse
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LEGACY = HERE.parent/'lavender-v10'
sys.path.insert(0, str(HERE.parent/'water-path'))
from percursos import AVATAR, FIELD, Trip, bridge, digest, grid_word, image
from percursos import DIRECTIONS

# (legacy number, initial tile, quay map, exterior door landing, active terminal number)
PORTS = {
    'JourneyPalletTownPortLodge': (38, (4, 6), (37, 0), (18, 24), 41),
    'JourneyCinnabarSailorsLodge': (29, (5, 9), (37, 8), (7, 15), 47),
    'JourneyRoute12SailorsLodge': (19, (5, 9), (76, 17), (11, 41), 45),
}


def transit(rom, core, name, data, out, pallet_248):
    lodge, start, coast, outside, terminal = PORTS[name]
    states, buttons, saves = [], [], {}
    out.mkdir(parents=True)

    def check(label, location, xy, mode=1):
        state = dict(label=label, map=game.location(), xy=game.position(),
                     mode=core.read8(AVATAR) & 31, geometry=game.var(0x40dc),
                     elevation=core.read8(0x0200159b) & 15,
                     inputs=len(buttons), unlocked=game.unlocked())
        print(name, label, state, flush=True)
        assert (state['map'], state['xy']) == (location, xy)
        assert state['unlocked'] and state['mode'] == mode and state['geometry'] == 13
        state['word'] = grid_word(core, *xy)
        frame = out/(label+'.png')
        image(core).save(frame)
        state['sha256'] = digest(frame.read_bytes())
        states.append(state)

    def cold(label, location, xy, mode=1):
        saves[label] = game.save_continue(out/(label+'.sav'))
        check(label, location, xy, mode)
        assert states[-2]['word'] == states[-1]['word']

    def door(button, target):
        for _ in range(8):
            game.press(button, 3, 48)
            if game.location() == target:
                game.press(0, 80, 0)
                return
        raise AssertionError(('door', target, game.location()))

    def travel(label, route, modes):
        assert len(route) == len(modes)
        for i, (symbol, mode) in enumerate(zip(route, modes)):
            key, dx, dy = DIRECTIONS[symbol]
            x, y = game.position()
            for _ in range(2):
                game.press(key, 1, 75)
                if game.position() != (x, y):
                    break
            if not game.unlocked():
                # Scott calls after several steps near the trees in Pallet.
                image(core).save(out/(label+f'-{i}-dialogo.png'))
                for _ in range(36):
                    game.press(2, 2, 60)
                    if game.unlocked():
                        break
            check(label+f'-{i}', coast, (x+dx, y+dy), int(mode))

    def embark():
        x, y = game.position()
        game.press(128, 1, 36)
        assert game.position() == (x, y)
        game.press(1, 1, 65)
        assert not game.unlocked()
        image(core).save(out/'surf.png')
        for _ in range(12):
            game.press(1, 1, 65)
            if game.unlocked() and core.read8(AVATAR) & 31 == 8:
                break
        game.press(0, 195, 0)
        check('embarque', coast, (x, y+1), 8)

    def blocked(label):
        game.press(128, 60, 42)
        check(label, coast, (13, 26))
        assert grid_word(core, 13, 27) == 0x340f

    with TemporaryDirectory() as tmp:
        seed = Path(tmp)/'v10.sav'
        seed.write_bytes(data)
        try:
            game = Trip(core, rom, seed, seed.parent, FIELD)
            game.buttons = buttons
            check('legado', (76, lodge), start)
            cold('pousada', (76, lodge), start)
            door(128, coast)
            check('saida', coast, outside)
            door(64, (76, terminal))
            check('entrada', (76, terminal), (11, 14))
            cold('terminal', (76, terminal), (11, 14))
            door(128, coast)
            check('volta', coast, outside)
            cold('cais', coast, outside)
            assert states[-1]['word'] == states[2]['word']
            if terminal == 41:
                travel('antes', 'L', '1')
                embark()
                travel('tabua', 'R', '8')
                game.press(64, 1, 42)
                check('sob', coast, (18, 25), 8)
                cold('surf-tabua', coast, (18, 25), 8)
                travel('desembarque', 'LURD', '8111')
                cold('pe-tabua', coast, (18, 25))
                travel('arvores', 'DLLLLL', '111111')
                if pallet_248:
                    travel('passagem', 'D', '1')
                    assert game.position() == (13, 27) and states[-1]['word'] == 0x3001
                    cold('grama', coast, (13, 27))
                    travel('retorno', 'U', '1')
                else:
                    blocked('bloqueio')
                    cold('arvore', coast, (13, 26))
                    blocked('bloqueio-retorno')
                travel('regresso', 'RRRRRUU', '1111111')
            elif terminal == 47:
                embark()
                travel('apoio', 'RU', '88')
                cold('surf-apoio', coast, (8, 15), 8)
                travel('rampa', 'DRUL', '8111')
                cold('pe-apoio', coast, (8, 15))
                travel('regresso', 'L', '1')
            else:
                travel('antes', 'DDDD', '1111')
                embark()
                cold('surf', coast, (11, 46), 8)
                travel('regresso', 'UUUUU', '11111')
            if terminal in (41, 47):
                tile = 'tabua' if terminal == 41 else 'apoio'
                points = {s['label']: s for s in states}
                wet, dry = (points[prefix+tile] for prefix in ('surf-', 'pe-'))
                assert wet['xy'] == dry['xy'] and wet['word'] == dry['word']
                assert (wet['elevation'], dry['elevation']) == (1, 3)
            assert game.position() == outside
            cold('fim', coast, outside)
        finally:
            core.stop()
    return dict(source=digest(data), track=states, inputs=buttons, saves=saves)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--roms', type=Path, default=ROOT/'roms')
    parser.add_argument('--pallet-248', action='store_true',
                        help='Testa em Pallet o novo passo sul, SAVE na grama e retorno.')
    args = parser.parse_args()
    core = bridge(args.library)
    core.read32.restype = ctypes.c_uint32
    seeds = LEGACY/'baterias-v10.zip'
    assert digest(seeds.read_bytes()) == '2077472e9096bde2f6349921a8b6cd17ccdf189d71f8109df4aa76b1ad521811'
    with ZipFile(seeds) as z:
        for ed in ('Normal', 'Hard'):
            old = json.loads((LEGACY/(ed+'.json')).read_bytes())
            rom = (args.roms/f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
            rows = {}
            report = dict(rom=digest(rom.read_bytes()), edition=ed, ports=rows)
            if args.pallet_248:
                report['pallet'] = 248
            for name in PORTS:
                data = z.read(f'{ed}/{name}.sav')
                assert digest(data) == old['cases'][name]['save_sha256']
                rows[name] = transit(rom, core, name, data, args.output/ed/name, args.pallet_248)
            assert report['rom'] == digest(rom.read_bytes())
            (args.output/ed/'registro.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    main()
