"""Water Path (37.56). Boot real land batteries, use buttons only, preserve both modes."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SEEDS = ROOT / 'Aqui/alerta-visual-234/ia1/v13/water-path.zip'
sys.path[:0] = [str(HERE.parent / 'campanha-lunar'), str(HERE.parent / 'lua')]
from surf import Campaign
from campanha import AVATAR, FIELD, Run, bridge, grid_word, image
from encontros import run_away

# x, y of the zero-height grass, starting y, route to SAVE, route after Continue.
# S is the ordinary Surf prompt facing east. The route back uses the legal beach.
TRIPS = {
    'pe-7': (15, 8, 7, 'DRR', 'LLU'),
    'pe-9': (15, 8, 9, 'URR', 'LLD'),
    'pe-20': (18, 19, 20, 'URR', 'LLD'),
    'mar-8': (15, 8, 7, 'SRD', 'ULL'),
    'mar-19': (18, 19, 20, 'UUSRD', 'ULLDD'),
    'terra-7': (15, 8, 7, 'SRDLLU', 'DRUL'),
    'terra-9': (15, 8, 7, 'SRDLLD', 'URUL'),
    'terra-18': (18, 19, 20, 'UUSRDLLU', 'DRULDD'),
    'terra-20': (18, 19, 20, 'UUSRDLLD', 'URULDD'),
}
DIRECTIONS = {'U': (64, 0, -1), 'D': (128, 0, 1), 'L': (32, -1, 0), 'R': (16, 1, 0)}


def digest(data):
    return sha256(data).hexdigest()


class Trip(Run):
    def press(self, key, hold=2, wait=42):
        self.buttons.append([key, hold, wait])
        super().press(key, hold, wait)

    def observe(self, label):
        x, y = self.position()
        mode = self.c.read8(AVATAR) & 31
        word = grid_word(self.c, x, y)
        assert self.unlocked() and self.location() == (37, 56) and self.var(0x40dc) == 13
        assert mode in (1, 8) and self.c.read8(0x0200159b) & 15 == word >> 12
        frame = self.out / (label + '.png')
        image(self.c).save(frame)
        self.track.append(dict(label=label, xy=[x, y], word=word, mode=mode,
                               sha256=digest(frame.read_bytes()), inputs=len(self.buttons)))
        return mode

    def move(self, direction, label):
        x, y = self.position()
        if direction == 'S':
            self.press(16, 1, 34)
            assert self.position() == (x, y) and self.c.read8(AVATAR) & 31 == 1
            self.press(1, 1, 65)
            assert not self.unlocked()
            image(self.c).save(self.out / 'pergunta.png')
            for _ in range(15):
                self.press(1, 1, 55)
                if self.unlocked() and self.position() == (x+1, y):
                    break
            self.c.frames(140, 0)
            assert self.position() == (x+1, y) and self.c.read8(AVATAR) & 31 == 8
        else:
            key, dx, dy = DIRECTIONS[direction]
            for _ in range(2):  # A tap can turn the avatar without moving it.
                self.press(key, 1, 38)
                if self.position() != (x, y):
                    break
            assert self.position() == (x+dx, y+dy), (label, direction, self.position())
            if not self.unlocked():
                for _ in range(60):
                    if self.unlocked() or self.c.read32(0x030067d8) == 0x080853fd:
                        break
                    self.c.frames(20, 0)
            if self.c.read32(0x030067d8) == 0x080853fd:
                self.c.frames(640, 0)
                assert self.c.read32(0x030067d8) == 0x080853fd
                battle = self.out / (label + '-batalha.png')
                image(self.c).save(battle)
                run_away(self, self.table, battle)
                assert self.c.read8(0x02000148) == 4 and self.position() == (x+dx, y+dy)
            if not self.unlocked() and self.c.read32(0x030067d8) == FIELD:
                # PokéNav calls can interrupt a step despite an active Repel.
                image(self.c).save(self.out / (label + '-dialogo.png'))
                for _ in range(36):
                    self.press(2, 2, 60)
                    if self.unlocked():
                        break
                assert self.position() == (x+dx, y+dy)
        self.observe(label)

    def save(self, name):
        before = self.track[-1]
        saved = self.save_continue(self.out / (name + '.sav'))
        self.observe(name)
        assert all(self.track[-1][k] == before[k] for k in ('xy', 'mode', 'word'))
        return saved


def record(rom, core, folder, seed, route, back):
    folder.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / 'terra.sav'
        file.write_bytes(seed)
        try:
            game = Trip(core, rom, file, file.parent, FIELD)
            game.table = Campaign(rom).symbols()
            game.out, game.buttons, game.track = folder, [], []
            assert game.observe('inicio') == 1
            for index, key in enumerate(route):
                game.move(key, f'ida-{index}')
            first = game.save('continue')
            for index, key in enumerate(back):
                game.move(key, f'volta-{index}')
            assert game.position() == tuple(game.track[0]['xy']) and game.track[-1]['mode'] == 1
            final = game.save('retorno')
            return dict(seed=digest(seed), outward=route, back=back, first=first, final=final,
                        inputs=game.buttons, track=game.track)
        finally:
            core.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--roms', type=Path, default=ROOT/'roms')
    args = parser.parse_args()
    core = bridge(args.library)
    core.read32.restype = ctypes.c_uint32
    assert digest(SEEDS.read_bytes()) == 'e68d3d38801266d022e289667f3609e6686a11d6d8a65e5497960f3bf888a1fd'
    expected = json.loads((ROOT/'mods/hoenn/gen1-4-ocupacao-silph/manifest.json').read_bytes())
    with ZipFile(SEEDS) as z:
        for ed in ('Normal', 'Hard'):
            rom = (args.roms/f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
            identity = digest(rom.read_bytes())
            assert identity == expected[ed]['rom_sha256']
            for name, (x, y, start_y, way, back) in TRIPS.items():
                dest = args.output / ed / name
                seed = z.read(f'{ed}/agua-{x}-{y}-{start_y}.sav')
                row = record(rom, core, dest, seed, way, back)
                row.update(edition=ed, rom=identity)
                (dest/'registro.json').write_text(json.dumps(row, indent=2)+'\n')
                point = row['track'][len(way)+1]
                print(ed, name, point['xy'], point['mode'], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O.')
    main()
