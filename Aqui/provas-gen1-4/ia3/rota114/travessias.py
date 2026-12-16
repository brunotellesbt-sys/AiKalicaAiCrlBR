"""Record a baseline on #253 with real SAVE and cold Continue. Run from repository root."""
import ctypes
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from costa import Coast, REVERSE, RIVER, ROUTES, SEA

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent/'water-path'), str(ROOT/'Aqui/ia6-kanto/golpes-rivais')]
from percursos import Trip, AVATAR, FIELD, Campaign, bridge, grid_word, image, digest, DIRECTIONS, run_away
from partidas import party
from validate_atlas_approved_routes import capture_atlas

PARTY = 0x020365CC


def badges(game):
    return [sum(1 << i for i in range(8) if game.flag(base+i)) for base in (0xB5D, 0x1AB0, 0x1040)]


def members(core):
    return [p for p in party(bytes(core.read8(PARTY+i) for i in range(600))) if p[0]]


# Fixture for the two identical Squirtle parties, before the initial in-game SAVE only.
def teach(core, waterfall):
    address = PARTY
    raw = bytes(core.read8(address+i) for i in range(100))
    pid, owner = struct.unpack_from('<II', raw)
    key = pid ^ owner
    def xor(buf):
        return bytearray(struct.pack('<12I', *(i ^ key for i in struct.unpack('<12I', buf))))
    plain = xor(raw[32:80])
    def check():
        return sum(struct.unpack('<24H', plain)) & 65535
    if check() != struct.unpack_from('<H', raw, 28)[0]:
        key = 0
        plain = xor(raw[32:80])
    assert check() == struct.unpack_from('<H', raw, 28)[0]
    move = 12 * int('112323000000231132231132'[pid % 24])
    struct.pack_into('<H', plain, move, 57)
    plain[move+8] = 15
    if waterfall:
        struct.pack_into('<H', plain, move+6, 127)
        plain[move+11] = 15
    core.write16(address+28, check())
    for i, v in enumerate(xor(plain)):
        core.write8(address+32+i, v)


class Voyage(Trip):
    version = 13

    def pos(self):
        return (*self.location(), *self.position())

    def observe(self, expected, mode=8):
        current = self.pos()
        word = grid_word(self.c, *self.position())
        assert self.unlocked() and current == expected, (expected, current, self.unlocked())
        assert word == self.coast.word(expected), (current, hex(word))
        assert self.c.read8(AVATAR) & 31 == mode and self.var(0x40DC) == self.version
        actual = self.c.read8(0x0200159B) & 15
        assert actual == self.elevation(expected, word, mode), (current, hex(word), mode, actual)
        self.track.append([*current, mode, word, len(self.buttons)])

    def elevation(self, pos, word, mode):
        assert word >> 12 == (1 if mode == 8 else 3)
        return word >> 12

    def snap(self, label):
        filename = label + '.png'
        assert filename not in self.files
        image(self.c).save(self.out / filename)
        self.files[filename] = digest((self.out / filename).read_bytes())

    def chart(self, label):
        before = self.pos()
        def capture(tag):
            ptr = self.c.read32(self.table['sJourneyWorldMap'][0])
            state = [self.c.read8(ptr+i) for i in range(2060, 2065)]
            self.atlas[label + '-' + tag] = [*before, *state]
            self.snap(label + '-' + tag)
        capture_atlas(dict(lib=self.c, s={k: v[0] for k, v in self.table.items()},
                           press=self.press, step=lambda n: self.c.frames(n, 0), picture=capture))
        self.press(2, wait=200)
        self.press(2, wait=90)
        self.observe(before)

    def resume(self, label, mode=8):
        pos = self.pos()
        self.observe(pos, mode)
        team, flags = members(self.c), badges(self)
        self.snap(label + '-antes')
        self.files[label + '.sav'] = self.save_continue(self.out / (label + '.sav'))
        self.observe(pos, mode)
        assert members(self.c) == team and badges(self) == flags
        self.snap(label + '-continue')
        self.saves[label] = [*pos, mode, len(self.track)-1]

    def crossing(self, label):
        self.snap(label + '-durante')
        self.c.frames(33, 0)

    def escape(self, label, start, key, border):
        run_away(self, self.table, self.out / (label+'.png'))
        assert self.c.read8(0x02000148) == 4

    def travel(self, route):
        for direction in route:
            start = self.pos()
            expected = self.coast.step(start, direction)
            border = start[:2] != expected[:2]
            label = f'passo-{len(self.steps)+1:03d}'
            key = DIRECTIONS[direction][0]
            if border:
                self.snap(label + '-antes')
            for _ in range(2):
                self.press(key, 1, 5)
                if border and self.pos() != start:
                    self.crossing(label)
                else:
                    self.c.frames(33, 0)
                if self.pos() != start:
                    break
            if not self.unlocked():
                self.c.frames(240, 0)
                self.snap(label + '-pausa')
                if self.c.read32(0x030067D8) == 0x080853FD:
                    self.c.frames(500, 0)
                    self.snap(label + '-batalha')
                    self.escape(label, start, key, border)
                for _ in range(50):
                    if self.unlocked():
                        break
                    self.press(2, 1, 55)
            self.observe(expected)
            self.steps.append([direction, len(self.track)-1])
            if border:
                self.snap(label + '-depois')
                print(self.out.name, label, expected, flush=True)

    def bump(self, key, label):
        start = self.pos()
        self.snap(label + '-antes')
        self.press(key, 60, 42)
        self.observe(start)
        self.snap(label + '-depois')
        self.blocked[label] = [*start, len(self.buttons)-1]

    def sea(self):
        self.resume('mar')
        self.bump(16, 'recife')
        self.chart('mar')
        for name, (directions, end) in ROUTES.items():
            self.travel(directions)
            self.observe(end)
            self.chart(name)
            self.resume(name)
            self.travel(''.join(REVERSE[d] for d in reversed(directions)))
            self.observe(SEA)
            self.resume('volta-' + name)

    def cascade(self, label, target, column=10):
        assert 9 <= column <= 12 and target in (9, 13)
        seen = []
        for _ in range(300):
            self.c.frames(1, 0)
            x, y = self.position()
            assert self.location() == (0, 29) and x == column and self.c.read8(AVATAR) & 31 == 8
            if y in (10, 11, 12) and y not in seen:
                seen.append(y)
                self.snap(f'{label}-{y}')
            if y == target:
                break
        assert seen == ([12, 11, 10] if target == 9 else [10, 11, 12]), seen
        self.c.frames(100, 0)
        self.observe((0, 29, column, target))

    def river(self, waterfall):
        assert badges(self) == [0, 0, 0]
        self.resume('margem', 1)
        self.press(32, 2, 65)
        self.press(1, 2, 65)
        assert not self.unlocked()
        self.snap('surf')
        for _ in range(12):
            self.press(1, 2, 65)
            if self.c.read8(AVATAR) & 31 == 8:
                break
        self.c.frames(180, 0)
        self.observe((0, 29, 12, 16))
        self.travel('LLUUU')
        base = (0, 29, 10, 13)
        self.observe(base)
        # Face north on the last water cell. Repeated UP enters the southward current.
        self.press(1, 2, 60)
        assert not self.unlocked()
        self.snap('queda')
        for _ in range(15):
            self.press(1, 2, 60)
            if self.unlocked():
                break
        if waterfall:
            self.cascade('subida', 9)
            self.resume('alto')
            self.press(128, 12, 0)
            self.cascade('descida', 13)
        else:
            self.observe(base)
            self.press(64, 30, 80)
        self.observe(base)
        self.snap('base')
        self.travel('DDD' + 'L'*10)
        self.observe(RIVER)
        self.bump(32, 'oeste')
        self.resume('rio')
        self.chart('rio')
        self.bump(32, 'oeste-continue')
        self.travel('R'*12)
        self.press(16, 2, 95)
        self.observe((0, 29, 13, 16), 1)
        self.resume('retorno', 1)
        assert badges(self) == [0, 0, 0]


def record(core, ed, scenario, folder):
    folder.mkdir(parents=True)
    rom = (ROOT / 'roms' / f'Pokemon-Journey-Gen1-4-{ed}.gba').resolve()
    manifest = json.loads((ROOT/'mods/hoenn/gen1-4-nicolas/manifest.json').read_bytes())[ed]
    data = rom.read_bytes()
    assert digest(data) == manifest['rom_sha256']
    sea = scenario == 'mar'
    if sea:
        archive = ROOT/f'Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip'
        member = 'A/lilycove.sav'
    else:
        archive = ROOT/'Aqui/integracao-ia1-pos-210/provas/saves.zip'
        member = ed + '/Pallet.sav'
    with TemporaryDirectory() as tmp, ZipFile(archive) as z:
        file = Path(tmp) / 'seed.sav'
        file.write_bytes(z.read(member))
        try:
            game = Voyage(core, rom, file, Path(tmp), FIELD)
            game.table, game.coast = Campaign(rom).symbols(), Coast(data)
            game.out, game.track, game.buttons, game.steps = folder, [], [], []
            game.files, game.saves, game.atlas, game.blocked = {}, {}, {}, {}
            original = members(core)
            if not sea:
                assert len(original) == 1 and original[0][0] == 7
                teach(core, scenario == 'com')
            core.write16(core.read32(0x030052CC) + 0x2198 + 2*0x21, 1600 if sea else 250)
            g, m, x, y = SEA if sea else (0, 29, 13, 16)
            game.warp((g, m), x, y)
            core.frames(140, 0)
            # No writes or warps beyond this point. Each leg starts with native SAVE/Continue.
            team, flags = members(core), badges(game)
            if sea:
                game.sea()
            else:
                game.river(scenario == 'com')
            # Friendship can increase between walks. Check it in the archived
            # batteries separately, retaining the complete identity at every boot.
            final = members(core)
            assert [p[:4] for p in team] == [p[:4] for p in final] and flags == badges(game)
            report = dict(rom=digest(data), seed=digest(file.read_bytes()), original=original,
                          team=team, final=final, badges=flags, gap=game.coast.gap(), files=game.files,
                          steps=game.steps, track=game.track, buttons=game.buttons,
                          saves=game.saves, atlas=game.atlas, blocked=game.blocked)
            (folder/'percurso.json').write_text(json.dumps(report, indent=1)+'\n')
        finally:
            core.stop()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Execute sem -O")
    library, output, *scenarios = sys.argv[1:]
    core = bridge(Path(library))
    core.read32.restype = ctypes.c_uint32
    for edition in ('Normal', 'Hard'):
        for scenario in scenarios or ['sem', 'com', 'mar']:
            record(core, edition, scenario, Path(output)/edition/scenario)
