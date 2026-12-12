"""Verify the recorded private v11/v12 Gen 1–4 Surf runs without a source tree."""
from collections import Counter
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import unittest
from zipfile import ZipFile

from PIL import Image

from atlas_surf_geometry import rasterize
from atlas_surf_truth import reference_blue_pixels
from prepare_surf_pilots import PILOTS, TARGETS
from test_lavender_save_migration import latest_save_block, rows

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT/'Aqui/provas-gen1-4/ia3'
ARCHIVE = HERE/'pilotos/provas.zip'
ROM = {
    'Normal': '61f048da7288417c61fb1a392393aabf3e3910cbe1765fe05faae09ebc454d7e',
    'Hard': 'aee76fed8cdddce8eed42fc4e708af730267fc398308801162e865c9533007a1',
}
WATER = {'Sea124': 0x1170, 'Sea144': 0x1170, 'Sea237': 0x112b, 'Sea243': 0x1170,
         'Sea244': 0x1170, 'Sea419': 0x112b, 'Sea465': 0x112b, 'Sea469': 0x112b, 'Scene071': 0x112b}
# Expected steps, crossings and blocked approaches, independent of controller script.
COUNTS = {11: {'paralela': (62, 2, 0), 'largo': (176, 6, 0), 'recife': (22, 4, 1)},
          12: {'paralela': (88, 4, 3), 'largo': (126, 4, 3), 'recife': (66, 4, 1)}}


class SurfPilots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = ZipFile(ARCHIVE)
        cls.addClassCleanup(cls.archive.close)
        cls.reports = {ed: json.loads(cls.archive.read(ed+'/percurso.json')) for ed in ROM}
        cls.ids = {r['mapa']: int(r['grupo'])*256+int(r['numero']) for r in rows(HERE/'fechamento/registro.tsv')}
        geometry = ROOT/'docs/design/atlas-surf-layout/native-chart-connected-review/source/geometry.json.gz'
        cls.origins = {r['name']: r['origin'] for r in json.loads(gzip.decompress(geometry.read_bytes()))['chunks']}

    def world(self, point):
        name, x, y = point
        ox, oy = self.origins[name]
        return ox+x, oy+y

    def test_native_identity_layouts_and_eight_compiled_maps(self):
        self.assertEqual(sha256(ARCHIVE.read_bytes()).hexdigest(),
                         'ae4afae001303496a8a1be813a8670c999bf18dbc9d520dc9d122f59dbfd2862')
        layout = self.archive.read('antes.json')
        self.assertEqual(layout, self.archive.read('depois.json'))
        self.assertEqual(json.loads(layout)['connected_maps_checked'], 663)
        for ed, report in self.reports.items():
            old = json.loads((HERE/f'lavender-v10/{ed}-v11.json').read_bytes())
            self.assertEqual(report['edition'], ed)
            self.assertEqual(report['public_sha256'], old['old_rom_sha256'])
            self.assertEqual(report['v11']['rom_sha256'], old['candidate_sha256'])
            for key in ('elf_sha256', 'compiled_sha256', 'marker_sha256', 'rules_offset'):
                self.assertEqual(report['v11'][key], old[key])
            self.assertEqual(report['v12']['rom_sha256'], ROM[ed])
            data = self.archive.read(ed+'/v12-marker.json')
            self.assertEqual(report['v12']['marker_sha256'], sha256(data).hexdigest())
            marker = json.loads(data)
            self.assertEqual(marker['boundaries'], {'paralela': 24, 'largo': 42, 'recife': 6})
            self.assertEqual(marker['removed_pixels'], sorted(map(list, set.union(*PILOTS.values()))))
            for version, key in [('v11', 'original_sha256'), ('v12', 'prepared_sha256')]:
                blocks = report[version]['blocks']
                for name in marker['changed_words_by_map']:
                    self.assertEqual(blocks[name]['sha256'], marker[key][f'data/layouts/{name}/map.bin'])
            for name, expected in marker['art_sha256'].items():
                self.assertEqual(report['v12']['blocks'][name]['sha256'], expected)

    def test_every_compiled_rescue_and_unchanged_lavender_prefix(self):
        pixels = reference_blue_pixels(ROOT/'mods/hoenn/lavender-coast-cut/mapa.png')
        expected = {}
        for case, removed in PILOTS.items():
            name, x, y = TARGETS[case]
            for cell in rasterize(pixels) - rasterize(pixels-removed):
                self.assertNotIn(cell, expected)
                expected[cell] = (self.ids[name], x, y)
        self.assertEqual(len(expected), 540)
        names = {self.ids[name]: name for name in self.origins}
        for ed, report in self.reports.items():
            for key in ('Rows', 'Targets'):
                before, after = [self.archive.read(f'{ed}/v{v}-{key}.bin') for v in (11, 12)]
                self.assertTrue(after.startswith(before))
                self.assertEqual(sha256(after).hexdigest(), report['v12']['migration'][key]['sha256'])
            targets = list(struct.iter_unpack('<HBB', self.archive.read(ed+'/v12-Targets.bin')))
            intervals = list(struct.iter_unpack('<HBBBB2x', self.archive.read(ed+'/v12-Rows.bin')))
            self.assertEqual((len(targets), len(intervals)), (9, 269))
            observed = {}
            for mid, y, left, end, idx in intervals[221:]:
                self.assertLess(left, end)
                for x in range(left, end):
                    cell = self.world((names[mid], x, y))
                    self.assertNotIn(cell, observed)
                    observed[cell] = targets[idx]
            self.assertEqual(observed, expected)

    def test_actual_saves_positions_versions_and_flags(self):
        with ZipFile(HERE/'lavender-v10/baterias-v10.zip') as old:
            for ed, report in self.reports.items():
                for case, target in TARGETS.items():
                    prior = None
                    for v in (11, 12):
                        run = report[f'v{v}']['cases'][case]
                        raw = self.archive.read(f'{ed}/{case}/v{v}.sav')
                        self.assertEqual(len(raw), 131072)
                        self.assertEqual(sha256(raw).hexdigest(), run['save_sha256'])
                        block = latest_save_block(raw)
                        name, x, y = run['steps'][0]
                        self.assertEqual(struct.unpack_from('<hhBB', block), (x, y, *divmod(self.ids[name], 256)))
                        self.assertEqual(struct.unpack_from('<H', block, 0x2198+2*0xdc)[0], v)
                        if v == 12:
                            self.assertEqual((name, x, y), target)
                            self.assertEqual(report['v11']['cases'][case]['save_sha256'], run['input_sha256'])
                            self.assertEqual(block[0x1e30:0x2198], prior[0x1e30:0x2198])
                        prior = block
                expected = json.loads((HERE/f'lavender-v10/{ed}-v11.json').read_bytes())['cases']
                self.assertEqual(report['v12']['legacy'].keys(), expected.keys())
                for case, result in report['v12']['legacy'].items():
                    before = old.read(f'{ed}/{case}.sav')
                    after = self.archive.read(f'{ed}/legado/{case}.sav')
                    self.assertEqual(sha256(before).hexdigest(), result['input_sha256'])
                    self.assertEqual(sha256(after).hexdigest(), result['save_sha256'])
                    block = latest_save_block(after)
                    self.assertEqual(block[0x1e30:0x2198], latest_save_block(before)[0x1e30:0x2198])
                    self.assertEqual(list(struct.unpack_from('<hhBB', block)), expected[case]['xy']+expected[case]['map'])
                    self.assertEqual(struct.unpack_from('<H', block, 0x2198+2*0xdc)[0], 12)

    def frame(self, ed, v, case, label):
        path = f'v{v}-{label}.png'
        expected = self.reports[ed][f'v{v}']['cases'][case]['images'][path]
        data = self.archive.read(f'{ed}/{case}/{path}')
        self.assertEqual(sha256(data).hexdigest(), expected)
        image = Image.open(BytesIO(data))
        self.assertEqual(image.size, (240, 160))
        return image

    def test_controller_round_trips_and_both_camera_banks(self):
        for ed, report in self.reports.items():
            for v, cases in COUNTS.items():
                for case, counts in cases.items():
                    run = report[f'v{v}']['cases'][case]
                    path = run['steps']
                    self.assertEqual((len(path)-1, len(run['seams']), len(run['bumps'])), counts)
                    self.assertEqual(path[0], path[-1])
                    self.assertIn(list(TARGETS[case]), path)
                    crossings = []
                    for p, q in zip(path, path[1:]):
                        self.assertEqual(sum(abs(a-b) for a, b in zip(self.world(p), self.world(q))), 1)
                        if p[0] != q[0]:
                            crossings.append((tuple(p), tuple(q)))
                    self.assertEqual(Counter(crossings), Counter((q, p) for p, q in crossings))
                    self.assertEqual(crossings, [(tuple(s['origin']), tuple(s['destination'])) for s in run['seams']])
                    for i, seam in enumerate(run['seams'], 1):
                        for side, point in [('before', 'origin'), ('after', 'destination')]:
                            name = seam[point][0].removeprefix('JourneyAtlas')
                            self.assertEqual(seam[side], [WATER[name]]*2)
                        prefix = f'divisa-{i:02}-'
                        for label in ('antes', 'travessia'):
                            self.frame(ed, v, case, prefix+label)
                        # Away from the avatar and the scrolling area banner.
                        phases = [self.frame(ed, v, case, prefix+label).crop((16, 34, 72, 128)).tobytes()
                                  for label in ('entrada', 'fase1', 'fase2', 'fase3')]
                        self.assertEqual(len(set(phases)), 4)
                    for i, bump in enumerate(run['bumps'], 1):
                        self.assertIn(bump['at'], path)
                        self.assertNotIn(bump['reef'], path)
                        name = bump['reef'][0].removeprefix('JourneyAtlas')
                        self.assertEqual(bump['word'], 0x1643 if WATER[name] == 0x112b else 0x15f9)
                        self.frame(ed, v, case, f'recife-{i}')
                    for label in ('continue', 'reaberto', 'referencia', 'volta'):
                        self.frame(ed, v, case, label)

    def test_both_zooms_show_removed_ink_and_preserve_green_detail(self):
        # Read each edit from another trip, outside both marker rectangles.
        for ed, report in self.reports.items():
            for v, ink in [(11, (49, 107, 181)), (12, (115, 189, 239))]:
                for case, pixels in PILOTS.items():
                    source = 'largo' if case == 'paralela' else 'paralela'
                    detail = 'atlas-sul' if case == 'recife' else 'atlas-2x'
                    for scale, tag in [(1, 'atlas-1x'), (2, detail)]:
                        frame = self.frame(ed, v, source, tag)
                        run = report[f'v{v}']['cases'][source]
                        px, py, zoom, left, top = run['atlas'][tag]
                        self.assertEqual((px, py), tuple(k//8 for k in self.world(run['steps'][0])))
                        self.assertEqual(zoom, scale-1)
                        for x, y in pixels:
                            for i in range(scale):
                                for j in range(scale):
                                    expected = (24, 115, 0) if (x, y, i, j) == (103, 74, 0, 1) else ink
                                    pos = (8+scale*(x-left)+i, 24+scale*(y-top)+j)
                                    self.assertEqual(frame.getpixel(pos), expected)

    def test_inventory_covers_each_end_and_every_remaining_double_lane(self):
        inventory = rows(HERE/'pilotos/triagem.tsv')
        ink = reference_blue_pixels(ROOT/'mods/hoenn/lavender-coast-cut/mapa.png') - set.union(*PILOTS.values())
        tips = {(x, y) for x, y in ink if len(ink & {(x-1, y), (x+1, y), (x, y-1), (x, y+1)}) < 2}
        squares = {(x, y) for x, y in ink if {(x+1, y), (x, y+1), (x+1, y+1)} <= ink}
        actual, windows = set(), set()
        for row in inventory:
            points = {tuple(map(int, p.split(','))) for p in row['pixels'].split()}
            if row['tipo'] == 'ponta':
                self.assertEqual(len(points), 1)
                actual.update(points)
            else:
                self.assertEqual(row['tipo'], 'faixas')
                self.assertEqual(row['triagem'], 'preservar')
                windows.update((x, y) for x, y in points if {(x+1, y), (x, y+1), (x+1, y+1)} <= points)
        self.assertEqual(actual, tips)
        self.assertEqual(windows, squares)
        self.assertEqual((len(inventory), len(tips), len(squares)), (86, 78, 70))

    def test_nine_unassigned_tips_have_three_observed_reefs_and_a_return(self):
        tips = {row['pixels'] for row in rows(HERE/'pilotos/triagem.tsv') if row['triagem'] == 'revisar em campo'}
        self.assertEqual(len(tips), 9)
        directions = dict(left=(-1, 0), right=(1, 0), up=(0, -1), down=(0, 1))
        for ed, report in self.reports.items():
            folder = HERE/'pilotos/pontas'/ed
            probes = json.loads((folder/'pontas.json').read_bytes())
            for key in ('rom_sha256', 'marker_sha256', 'elf_sha256'):
                self.assertEqual(probes[key], report['v12'][key])
            self.assertEqual(probes['tips'].keys(), tips)
            for pixel, probe in probes['tips'].items():
                path = [self.world(p) for p in probe['steps']]
                x, y = map(int, pixel.split(','))
                center = (x*8+4, y*8+4)
                self.assertEqual(path[8], center)
                self.assertEqual(path[-9:], path[:9][::-1])
                for p, q in zip(path, path[1:]):
                    self.assertEqual(sum(abs(a-b) for a, b in zip(p, q)), 1)
                self.assertEqual(len(probe['blocked']), 3)
                for direction, block in probe['blocked'].items():
                    dx, dy = directions[direction]
                    d = block['distance']
                    self.assertIn(d, (2, 3))
                    self.assertIn(block['word'], (0x15f9, 0x1643))
                    self.assertIn(self.world(block['at']), path)
                    self.assertEqual(self.world(block['at']), (center[0]+dx*d, center[1]+dy*d))
                    self.assertNotIn((center[0]+dx*(d+1), center[1]+dy*(d+1)), path)
                self.assertEqual(sha256((folder/(pixel+'.png')).read_bytes()).hexdigest(), probe['frame_sha256'])

    def test_gallery_is_the_same_field_position_as_the_native_capture(self):
        for version, place in [(11, 'antes'), (12, 'depois')]:
            for case, target in TARGETS.items():
                case_path = f'Normal/{case}/v{version}-referencia.png'
                media = HERE/'pilotos'/place/(case+'-mgba.png')
                self.assertEqual(media.read_bytes(), self.archive.read(case_path))
                for ed, report in self.reports.items():
                    run = report[f'v{version}']['cases'][case]
                    self.assertIn(list(target), run['steps'])
                    # Exclude the sprite, its animation and the moving map banner.
                    normal = self.frame('Normal', version, case, 'referencia')
                    other = self.frame(ed, version, case, 'referencia')
                    for bounds in [(0, 40, 96, 160), (144, 40, 240, 160)]:
                        self.assertEqual(normal.crop(bounds).tobytes(), other.crop(bounds).tobytes())
