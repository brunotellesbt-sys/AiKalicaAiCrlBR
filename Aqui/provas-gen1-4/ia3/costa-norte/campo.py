"""Cold-start real IA 2 saves, then cross Cinnabar from Route 21 and back in Surf."""
import ctypes
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent/'rota114'))
from costa import REVERSE, Coast
from travessias import Voyage, Campaign, FIELD, badges, bridge, digest, members
from water_path_saves import slots

SOURCE = ROOT/'Aqui/provas-ia2-gen1-4'
BASIS = {
    'costa-234': '43f3c2abaf2c7495ac78216a9fe93fe3094da927c4506751008a6b4e3d8a28ac',
    'fallarbor-234/rota114': 'e0bdc7da9eaf1d5cb41b92efcfef9e5fa515b051f63b2c5779e9c67f6ea3fa96',
}
START = (37, 40, 19, 49)
NORTH = (37, 8, 19, 0)
QUAY = (37, 8, 8, 15)
SOUTH = (91, 82, 2, 0)
WEST = 'L'*4 + 'U'*5 + 'L'*9 + 'D'*3 + 'L'*3 + 'D'*18
DECK = {(37, 8, x, 15): 0xF3F8 if x == 4 else 0xF3F9 for x in range(4, 9)}
EDGE = (37, 40, 21, 49)
CHANNEL = {**DECK, EDGE: 0x01E0}


class Harbor(Coast):
    def __init__(self, data):
        super().__init__(data)
        self.channel = CHANNEL.copy()
        if digest(data) in {
            '290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee',
            '10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda',
        }:
            # After #257 the westernmost post moved one tile east.
            self.channel[37, 8, 4, 15] = 0x112B
            self.channel[37, 8, 5, 15] = 0xF3F8


    def step(self, pos, key):
        dest = self.adjacent(pos, key)
        if dest not in self.channel:
            return super().step(pos, key)
        assert self.adjacent(dest, REVERSE[key]) == pos and self.word(dest) == self.channel[dest]
        return dest


class Passage(Voyage):
    def elevation(self, pos, word, mode):
        if pos in self.coast.channel:
            assert word == self.coast.channel[pos] and mode == 8
            return 0 if pos == EDGE else 1
        return super().elevation(pos, word, mode)

    def crossing(self, label):
        # Preserve the 33 idle frames and sample scroll before the camera settles.
        for frame in (9, 12, 15, 18):
            self.c.frames(3, 0)
            self.snap(f'{label}-quadro-{frame:02d}')
        self.c.frames(21, 0)

    def cross(self):
        self.observe(START)
        self.travel('D')
        self.observe(NORTH)
        self.resume('telhado')
        self.chart('telhado')
        self.travel('LL')
        for x in range(17, 23):
            self.observe((37, 8, x, 0))
            self.bump(128, f'teto-{x}')
            if x <= 21:
                self.travel('U')
                if x == 21:
                    self.resume('borda')
                self.travel('D')
                self.observe((37, 8, x, 0))
            else:
                self.bump(64, f'limite-{x}')
            if x < 22:
                self.travel('R')
        self.travel('LLLU')
        self.observe(START)
        self.travel(WEST)
        self.observe((37, 8, 3, 15))
        self.travel('RRRRR')
        self.observe(QUAY)
        self.chart('cais')
        self.resume('cais')
        self.travel('DDDDD')
        self.observe(SOUTH)
        self.chart('sul')
        self.resume('sul')
        self.travel('UUUUU')
        self.observe(QUAY)
        self.travel('LLLLL')
        self.travel(''.join(REVERSE[d] for d in reversed(WEST)))
        self.observe(START)
        self.chart('rota21')
        self.resume('rota21')


def replay(core, rom, seed, out, label):
    out.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'origem.sav'
        file.write_bytes(seed)
        try:
            game = Passage(core, rom, file, Path(tmp), FIELD)
            game.table, game.coast = Campaign(rom).symbols(), Harbor(rom.read_bytes())
            game.out, game.track, game.buttons, game.steps = out, [], [], []
            game.files, game.saves, game.blocked, game.atlas = {}, {}, {}, {}
            assert badges(game) == [255]*3
            team = members(core)
            if label == 'norte':
                game.cross()
            else:
                game.observe((0, 29, 11, 9) if label == 'alto' else (0, 29, 0, 16))
                game.resume('novo')
                if label == 'alto':
                    game.press(128, 12, 0)
                    game.cascade('descida', 13, column=11)
                else:
                    game.bump(32, 'oeste')
            assert badges(game) == [255]*3
            last = slots(seed)[1]
            for name in game.saves:
                backup, current = slots((out/(name+'.sav')).read_bytes())
                assert backup == last
                last = current
            return dict(seed=digest(seed), team=team, track=game.track, steps=game.steps,
                        files=game.files, inputs=game.buttons, saves=game.saves,
                        blocked=game.blocked, atlas=game.atlas)
        finally:
            core.stop()


def main(library, roms, output):
    if not __debug__:
        raise RuntimeError('Execute sem -O')
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    for ed in ('Normal', 'Hard'):
        rom = Path(roms).resolve()/f'Pokemon-Journey-Gen1-4-{ed}.gba'
        sha = digest(rom.read_bytes())
        cases = {}
        for folder, expected in BASIS.items():
            archive = SOURCE/folder/'campo.zip'
            assert digest(archive.read_bytes()) == expected
            with ZipFile(archive) as z:
                entries = {'norte': '37-40-base'} if folder == 'costa-234' else {k:k for k in ('oeste', 'volta', 'alto')}
                for name, source in entries.items():
                    seed = z.read(f'{ed}/{source}.sav')
                    print(ed, name, flush=True)
                    cases[name] = replay(core, rom, seed, Path(output)/ed/name, name)
        assert sha == digest(rom.read_bytes())
        (Path(output)/ed/'registro.json').write_text(json.dumps(dict(rom=sha, cases=cases), indent=1)+'\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
