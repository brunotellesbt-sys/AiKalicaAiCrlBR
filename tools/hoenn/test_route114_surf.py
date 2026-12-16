"""Case 10, #234. Pin #253's blocked mouth separately from the future native acceptance run."""
from io import BytesIO
import json
from runpy import run_path
from struct import pack, unpack, unpack_from
import unittest
from zipfile import ZipFile

from PIL import Image

from water_path_saves import EDITIONS, ROOT, PAYLOAD, digest, slots

BASE = ROOT/'Aqui/provas-gen1-4/ia3/rota114'
COAST = run_path(str(BASE/'costa.py'))
READER = run_path(str(ROOT/'Aqui/ia6-kanto/golpes-rivais/partidas.py'))
ARCHIVE = 'c9235edca4fbeefafb6696fc510e32b619cb06c4d572ffac8ecf88a775c1d95f'
# Coordinate pairs independently observed on either side of the 17 seams.
EDGES = [
    ((95, 67, 6, 0), (92, 0, 6, 23)), ((92, 0, 23, 1), (92, 1, 0, 1)),
    ((92, 1, 31, 1), (92, 2, 0, 1)), ((92, 2, 31, 1), (92, 3, 0, 1)),
    ((92, 3, 23, 1), (91, 84, 0, 15)), ((91, 84, 38, 15), (92, 4, 0, 1)),
    ((92, 4, 0, 1), (95, 65, 0, 9)), ((95, 65, 9, 0), (95, 62, 1, 6)),
    ((95, 62, 1, 0), (91, 82, 1, 7)), ((91, 82, 1, 0), (37, 8, 7, 19)),
    ((95, 67, 6, 31), (95, 72, 6, 0)), ((95, 72, 6, 14), (92, 53, 8, 0)),
    ((92, 53, 8, 24), (92, 64, 6, 0)), ((92, 64, 6, 0), (92, 74, 15, 0)),
    ((92, 74, 30, 0), (92, 71, 0, 0)), ((92, 71, 0, 0), (92, 69, 0, 1)),
    ((92, 69, 7, 1), (0, 30, 0, 32)),
]


def identity(raw):
    """Separate friendship from all other fields, including HP, PP, moves and experience."""
    pid, owner = unpack_from('<II', raw)
    plain = pack('<12I', *(i ^ pid ^ owner for i in unpack_from('<12I', raw, 32)))
    checksum, = unpack_from('<H', raw, 28)
    if sum(unpack('<24H', plain)) & 65535 != checksum:
        plain = raw[32:80]
    if sum(unpack('<24H', plain)) & 65535 != checksum:
        raise ValueError('Invalid party member')
    index = 12 * int('000000112323112323112323'[pid % 24]) + 9
    return raw[:28] + raw[30:32] + plain[:index] + plain[index+1:] + raw[80:], plain[index]


class Route114History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = ZipFile(BASE/'provas.zip')
        cls.addClassCleanup(cls.archive.close)

    def records(self):
        for ed in EDITIONS:
            for name in ('sem', 'com', 'mar'):
                prefix = f'{ed}/{name}/'
                yield ed, name, prefix, json.loads(self.archive.read(prefix+'percurso.json'))

    def test_pinned_game_media_and_atlas(self):
        self.assertEqual(digest((BASE/'provas.zip').read_bytes()), ARCHIVE)
        manifest = json.loads((ROOT/'mods/hoenn/gen1-4-nicolas/manifest.json').read_bytes())
        self.assertEqual(len(self.archive.namelist()), len(set(self.archive.namelist())))
        for ed in EDITIONS:
            for name, size in [('0-29', (640, 1280)), ('0-30', (640, 1280)),
                               ('37-8', (384, 320)), ('95-67', (128, 512))]:
                with Image.open(BytesIO(self.archive.read(f'{ed}/mapas/{name}.png'))) as frame:
                    self.assertEqual(frame.size, size)
                    frame.verify()
        for ed, case, prefix, r in self.records():
            self.assertEqual(r['rom'], manifest[ed]['rom_sha256'])
            for name, sha in r['files'].items():
                data = self.archive.read(prefix+name)
                self.assertEqual(digest(data), sha)
                if name.endswith('.png'):
                    with Image.open(BytesIO(data)) as frame:
                        self.assertEqual((frame.format, frame.size), ('PNG', (240, 160)))
                        frame.verify()
            gps = {'mar': [13, 70], 'cinnabar': [33, 62], 'rota115': [18, 77]}
            for name, point in (gps if case == 'mar' else {'rio': [17, 76]}).items():
                for zoom in (1, 2):
                    label = f'{name}-atlas-{zoom}x'
                    self.assertEqual(r['atlas'][label][:7], r['saves'][name][:4] + point + [zoom-1])
                    self.assertIn(label+'.png', r['files'])

    def test_both_slots_and_every_member_after_each_cold_continue(self):
        for ed, case, prefix, r in self.records():
            sea = case == 'mar'
            seed = (ROOT/f'Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/balcao/{ed}.zip'
                    if sea else ROOT/'Aqui/integracao-ia1-pos-210/provas/saves.zip')
            with ZipFile(seed) as z:
                data = z.read('A/lilycove.sav' if sea else ed+'/Pallet.sav')
            self.assertEqual(digest(data), r['seed'])
            prev = slots(data)[1]
            self.assertEqual(r['badges'], [255 if sea else 0]*3)
            chain = (['mar', 'cinnabar', 'volta-cinnabar', 'rota115', 'volta-rota115'] if sea
                     else ['margem'] + (['alto'] if case == 'com' else []) + ['rio', 'retorno'])
            self.assertEqual(list(r['saves']), chain)
            last = None
            for name, (g, m, x, y, mode, j) in r['saves'].items():
                backup, current = slots(self.archive.read(prefix+name+'.sav'))
                self.assertEqual(backup, prev)
                prev = current
                block = current[1][PAYLOAD:]
                self.assertEqual(unpack_from('<HHBB', block), (x, y, g, m))
                self.assertEqual(unpack_from('<HH', block, 0x1600), (x+7, y+7))
                self.assertEqual((block[0x15f5], block[0x15fb] & 15), {1: (243, 3), 8: (245, 1)}[mode])
                self.assertEqual(unpack_from('<H', block, 0x2198+2*0xdc)[0], 13)
                for base in (0xB5D, 0x1AB0, 0x1040):
                    for flag in range(base, base+8):
                        self.assertEqual(bool(block[0x1e30+flag//8] & (1 << (flag % 8))), sea)
                self.assertEqual(r['track'][j][:5], [g, m, x, y, mode])
                self.assertEqual(r['track'][j][:6], r['track'][j-1][:6])
                self.assertEqual(block[0x234], 6 if sea else 1)
                raw = block[0x238:0x238+100*block[0x234]]
                team = [list(row) for row in READER['party'](raw)]
                state = [identity(raw[i:i+100]) for i in range(0, len(raw), 100)]
                if last is None:
                    self.assertEqual(team, r['team'])
                else:
                    for (prev_mon, prev_friend), (mon, friend) in zip(last, state, strict=True):
                        self.assertEqual(mon, prev_mon)
                        self.assertLessEqual(prev_friend, friend)
                last = state
            self.assertEqual(team, r['final'])

    def test_every_step_and_both_directions_of_every_seam(self):
        for ed, case, prefix, r in self.records():
            self.assertEqual(len(r['steps']), 624 if case == 'mar' else 30)
            edges = []
            for step, (direction, index) in enumerate(r['steps'], 1):
                prev, curr = r['track'][index-1:index+1]
                key, dx, dy = {'U': (64, 0, -1), 'D': (128, 0, 1),
                               'R': (16, 1, 0), 'L': (32, -1, 0)}[direction]
                self.assertEqual(r['buttons'][prev[-1]][0], key)
                self.assertLess(prev[-1], curr[-1])
                self.assertEqual((prev[4], curr[4], curr[5] >> 10), (8, 8, 4))
                if prev[:2] == curr[:2]:
                    self.assertEqual(curr[2:4], [prev[2]+dx, prev[3]+dy])
                else:
                    edges.append((tuple(prev[:4]), tuple(curr[:4])))
                    for phase in ('antes', 'durante', 'depois'):
                        self.assertIn(f'passo-{step:03d}-{phase}.png', r['files'])
            expected = []
            if case == 'mar':
                for leg in (EDGES[:10], EDGES[10:]):
                    expected.extend(leg)
                    expected.extend((b, a) for a, b in reversed(leg))
            self.assertEqual(edges, expected)

    def test_waterfall_requires_move_and_neither_face_opens_on_253(self):
        for ed, case, prefix, r in self.records():
            sea = case == 'mar'
            self.assertEqual(r['gap'], dict(sea_xy=[-65, 16], reef_x=-64,
                                            missing_x=[-63, -1], missing_columns=63))
            self.assertEqual(list(r['blocked']), ['recife'] if sea else ['oeste', 'oeste-continue'])
            for name, (*pos, index) in r['blocked'].items():
                self.assertEqual(pos, [95, 67, 6, 17] if sea else [0, 29, 0, 16])
                self.assertEqual(r['buttons'][index], [16 if sea else 32, 60, 42])
                self.assertIn(pos+[8], [row[:5] for row in r['track'] if row[-1] == index+1])
            if not sea:
                self.assertEqual(r['team'][0][2], [57, 39, 55, 127 if case == 'com' else 0])
                self.assertEqual(r['saves']['margem'][:5], [0, 29, 13, 16, 1])
                self.assertEqual(r['saves']['retorno'][:5], [0, 29, 13, 16, 1])
                self.assertIn([0, 29, 10, 13, 8], [row[:5] for row in r['track']])
                self.assertEqual(min(row[3] for row in r['track']), 9 if case == 'com' else 13)
                for phase in ('subida', 'descida'):
                    for y in (10, 11, 12):
                        self.assertEqual(f'{phase}-{y}.png' in r['files'], case == 'com')


class CandidatePlanner(unittest.TestCase):
    class Coast(COAST['Coast']):
        """The west spillway leads to north/south branches with signed offsets."""
        def __init__(self):
            super().__init__(b'')
            self.maps = {
                (0, 29): (1, 17, None, [(3, 16, 96, 7)]),
                (96, 7): (1, 1, None, [(4, -16, 0, 29), (2, -9, 37, 8), (1, -5, 0, 30)]),
                (37, 8): (10, 19, None, [(1, 9, 96, 7)]),
                (0, 30): (6, 36, None, [(2, 5, 96, 7)]),
            }
            self.reef = None

        def layout(self, g, m):
            return self.maps[g, m]

        def word(self, pos):
            return 0x15F9 if pos == self.reef else 0x1170

    def test_requires_west_first_and_both_destinations(self):
        coast = self.Coast()
        self.assertEqual(COAST['routes'](coast), {'cinnabar': 'LU', 'rota115': 'L'+'D'*36})
        coast.maps[0, 29][3].clear()
        with self.assertRaisesRegex(ValueError, 'oeste'):
            COAST['routes'](coast)

    def test_no_return_or_impassable_destination_cannot_pass(self):
        coast = self.Coast()
        coast.maps[37, 8][3].clear()
        with self.assertRaisesRegex(ValueError, 'cinnabar'):
            COAST['routes'](coast)
        coast = self.Coast()
        coast.reef = (0, 30, 5, 35)
        with self.assertRaisesRegex(ValueError, 'rota115'):
            COAST['routes'](coast)

    def test_first_covered_but_blocked_face_cannot_fall_through(self):
        coast = self.Coast()
        coast.maps[0, 29][3].insert(0, (3, 16, 96, 8))
        coast.maps[96, 8] = (1, 1, None, [(4, -16, 0, 29)])
        coast.reef = (96, 8, 0, 0)
        with self.assertRaises(AssertionError):
            COAST['routes'](coast)
