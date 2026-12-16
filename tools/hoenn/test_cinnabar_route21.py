"""Independent checks of IA 3's native crossings on the #256 campaign pair."""
from collections import Counter
from io import BytesIO
import json
from struct import unpack_from
import unittest
from zipfile import ZipFile

from PIL import Image

from water_path_saves import ROOT, CASES, EDITIONS, PAYLOAD, WATER, digest, slots

IA3 = ROOT/'Aqui/provas-gen1-4/ia3'
PROOF = IA3/'costa-norte/provas.zip'
LAYERS = ['gen1-4-costa-234', 'gen1-4-fallarbor', 'gen1-4-lavender-norte']


def scroll(read, number, start, end):
    """Track the same textured pixels throughout the 16-pixel camera movement."""
    city, other = (start, end) if start[:2] == [37, 8] else (end, start)
    if other[:2] == [37, 40]:
        offset = 16
        # The call window in crossing 10 covers screen lines 138 and below.
        if city[2] == 3:
            left, top, width, height = 148, 88, 60, 44
        else:
            left, top, width, height = 112 + (17 - city[2])*16, 106, 90, 16
    else:
        offset = -16
        left, top, width, height = 128, 25, 32, 28
    first, last = (0, offset) if start == city else (offset, 0)
    sign = 1 if last > first else -1
    frames = ['antes', 'quadro-09', 'quadro-12', 'quadro-15', 'quadro-18', 'depois']
    shifts = []
    for tag in frames:
        frame = Image.open(BytesIO(read(f'passo-{number:03d}-{tag}.png'))).convert('RGB')
        if frame.size != (240, 160):
            raise ValueError('frame size')
        def crop(y):
            return frame.crop((left, top+y, left+width, top+y+height)).tobytes()
        if tag == 'antes':
            original = crop(first)
        matches = [i for i in range(17) if crop(first+sign*i) == original]
        if len(matches) != 1:
            raise ValueError((number, tag, matches))
        shifts.append(matches[0])
    if shifts[-1] != 16 or shifts != sorted(shifts) or not any(0 < x < 16 for x in shifts):
        raise ValueError((number, shifts))
    return shifts


class NorthCoast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = ZipFile(PROOF)
        cls.addClassCleanup(cls.archive.close)

    def read(self, path):
        return json.loads(self.archive.read(path))

    def test_menu_saves_and_edition_identity(self):
        self.assertEqual(digest(PROOF.read_bytes()), '61a25b9b600bef5cb2e48faf755828ab3b8f3ac0075756d646aa91a9a9c6f8a1')
        self.assertEqual(len(set(self.archive.namelist())), len(self.archive.namelist()))
        layers = [(ROOT/'mods/hoenn'/name/'manifest.json').read_bytes() for name in LAYERS]
        for ed in EDITIONS:
            old = json.loads((ROOT/'mods/hoenn/gen1-4-nicolas/manifest.json').read_bytes())[ed]['rom_sha256']
            for raw in layers:
                layer = json.loads(raw)[ed]
                self.assertEqual(layer['parent_sha256'], old)
                old = layer['rom_sha256']
            for folder in ('campo', 'ports', 'cross'):
                self.assertEqual(self.read(f'{folder}/{ed}/registro.json')['rom'], old)
            self.assertEqual(self.read('path/resumo.json')['editions'][ed]['rom'], old)
            sea = self.read(f'replay/{ed}/resumo.json')
            self.assertEqual(sea['rom'], old)
            self.assertEqual(sea['intermediate']+[sea['manifest']], list(map(digest, layers)))
            self.assertEqual(len(sea['cases']), 12)
            with ZipFile(IA3/'rota114/provas.zip') as base:
                for name, row in sea['cases'].items():
                    self.saves(f'replay/{ed}/{name}', row, base.read(f'{ed}/{name}.sav'))
                old_route = json.loads(base.read(f'{ed}/mar/percurso.json'))
                new = sea['cases']['mar/mar']
                self.assertEqual(new['atlas'], old_route['atlas'])
                self.assertEqual(new['steps'], [[key, i+1] for key, i in old_route['steps']])
                self.assertEqual([v[:6] for v in new['track'][1:]], [v[:6] for v in old_route['track']])
            for name, row in self.read(f'campo/{ed}/registro.json')['cases'].items():
                folder, key = ('costa-234', '37-40-base') if name == 'norte' else ('fallarbor-234/rota114', name)
                with ZipFile(ROOT/'Aqui/provas-ia2-gen1-4'/folder/'campo.zip') as base:
                    self.saves(f'campo/{ed}/{name}', row, base.read(f'{ed}/{key}.sav'))
            self.assertEqual(len([p for p in self.archive.namelist() if f'/{ed}/' in p and p.endswith('.sav')]), 60)

    def saves(self, prefix, row, source):
        self.assertEqual(digest(source), row['seed'])
        previous = slots(source)[1]
        for file, expected in row['files'].items():
            self.assertEqual(digest(self.archive.read(f'{prefix}/{file}')), expected)
        for label, (g, m, x, y, mode, index) in row['saves'].items():
            backup, current = slots(self.archive.read(f'{prefix}/{label}.sav'))
            self.assertEqual(backup, previous)
            self.assertEqual(unpack_from('<HHBB', current[1], PAYLOAD), (x, y, g, m))
            self.assertEqual(row['track'][index][:5], [g, m, x, y, mode])
            self.assertEqual(row['track'][index-1][:6], row['track'][index][:6])
            previous = current

    def test_north_to_south_both_directions_and_camera(self):
        for ed in EDITIONS:
            case = self.read(f'campo/{ed}/registro.json')['cases']['norte']
            track = case['track']
            self.assertEqual(len(case['steps']), 126)
            self.assertEqual(track[0][:6], track[-1][:6])
            self.assertEqual(track[0][:5], [37, 40, 19, 49, 8])
            borders = Counter()
            for n, (direction, j) in enumerate(case['steps'], 1):
                a, b = track[j-1][:4], track[j][:4]
                self.assertEqual(track[j][4], 8)
                self.assertEqual(case['inputs'][track[j-1][-1]][0], dict(L=32, R=16, U=64, D=128)[direction])
                if a[:2] == b[:2]:
                    dx, dy = dict(L=(-1,0), R=(1,0), U=(0,-1), D=(0,1))[direction]
                    self.assertEqual(b[2:], [a[2]+dx, a[3]+dy])
                    continue
                city, other = (a,b) if a[:2] == [37,8] else (b,a)
                self.assertEqual(city[:2], [37,8])
                north = city[3] == 0
                if north:
                    self.assertEqual(other, [37,40,city[2],49])
                else:
                    self.assertEqual([city,other], [[37,8,8,19],[91,82,2,0]])
                self.assertEqual(direction, 'U' if (a == city) == north else 'D')
                borders[city[2], direction] += 1
                scroll(lambda f: self.archive.read(f'campo/{ed}/norte/{f}'), n, a, b)
            self.assertEqual(borders, Counter((x, d) for x in (3,8,17,18,19,19,20,21) for d in 'UD'))
            self.assertEqual(case['saves']['borda'][:5], [37,40,21,49,8])
            self.assertEqual(track[case['saves']['borda'][-1]][5], 0x01e0)
            for x in range(17,23):
                *pos, k = case['blocked'][f'teto-{x}']
                self.assertEqual(pos, [37,8,x,0])
                self.assertEqual(case['inputs'][k], [128,60,42])
            for name, point in dict(telhado=[35,59], cais=[34,61], sul=[33,62], rota21=[35,59]).items():
                for zoom in (1,2):
                    self.assertEqual(case['atlas'][f'{name}-atlas-{zoom}x'][4:7], point+[zoom-1])

    def test_two_levels_and_water_path(self):
        for ed in EDITIONS:
            ports = self.read(f'ports/{ed}/registro.json')['ports']
            self.assertEqual(sum(len(r['saves']) for r in ports.values()), 18)
            for name, row in ports.items():
                states = {v['label']:v for v in row['track']}
                for label, sha in row['saves'].items():
                    raw = self.archive.read(f'ports/{ed}/{name}/{label}.sav')
                    self.assertEqual(digest(raw), sha)
                    self.assertEqual(unpack_from('<HHBB', slots(raw)[1][1], PAYLOAD),
                                     (*states[label]['xy'], *states[label]['map']))
                self.assertEqual(states['saida']['xy'],states['fim']['xy'])
                if 'Cinnabar' in name:
                    self.assertEqual(states['entrada']['map'], [76,47])
                    for key, mode, z in [('pe-apoio',1,3),('surf-apoio',8,1)]:
                        r = states[key]
                        self.assertEqual((r['xy'],r['word'],r['mode'],r['elevation']), ([8,15],0xf3f9,mode,z))
            rows = self.read('path/resumo.json')['editions'][ed]['cases']
            trips = self.read(f'cross/{ed}/registro.json')['cases']
            for name, (start, end, _) in CASES.items():
                for label, point in [('retorno',start),('continue',end)]:
                    key = f'{name}/{label}'
                    raw = self.archive.read(f'path/{ed}/{key}/novo.sav')
                    self.assertEqual(digest(raw), trips[key]['source'])
                    self.assertEqual(unpack_from('<HHBB', slots(raw)[1][1], PAYLOAD), (*point,37,56))
                    for state in (rows[key]['first'], rows[key]['after'], trips[key]['track'][0], trips[key]['track'][-1]):
                        self.assertEqual((state['xy'],state['mode']), (list(point), 8 if point in WATER else 1))
