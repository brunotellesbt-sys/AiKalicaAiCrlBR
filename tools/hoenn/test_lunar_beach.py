"""Replay the v12 chart edit and inspect private v13 mGBA exports without an ARM build."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
import unittest
from zipfile import ZipFile

from PIL import Image

from atlas_surf_truth import array_values, decode_atlas
from prepare_atlas_route_pruning import edit_atlas
from prepare_lunar_beach import MOON, SEA, V12_MARKER, terrain
from test_lavender_save_migration import latest_save_block

HERE = Path(__file__).resolve().parents[2]/'Aqui/provas-gen1-4/ia3'
ARCHIVE = HERE/'lua/provas.zip'
ADDED = {(96, 36), (97, 36), (97, 35), (98, 35), (99, 35), (99, 34), (99, 33)}
ROMS = {
    'Normal': ('03ff6b09761377b9cabb92402a733b8ec349f25430c85e170d7f44bf722ab29e',
               '035d4dd16e840959b4c24e1e241c60afc9621277e33303aa2889fa218b37169b'),
    'Hard': ('c2326a1d85ec7b32cb9f8753e23f46405cbe4e9fed4ae0f19ee88228f30381d9',
             '0f44ee68f061fd43381e6656529e7c292c5ffa62d68d1951d6d79f2474b9e890'),
}


def digest(raw):
    return sha256(raw).hexdigest()


class LunarBeach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zip = ZipFile(ARCHIVE)
        cls.addClassCleanup(cls.zip.close)
        cls.runs = {ed: json.loads(cls.zip.read(ed+'/percurso.json')) for ed in ROMS}
        cls.marker = json.loads(cls.zip.read('.journey-lunar-beach'))
        cls.grid = struct.unpack('<2968H', cls.zip.read('praia.bin'))

    def test_bound_private_editions_and_layout_inputs(self):
        self.assertEqual(digest(ARCHIVE.read_bytes()),
                         'd230b172935e8e8bdd776262fde99d3e8a663d05db4383d9b58cfcf631691a06')
        self.assertTrue(json.loads(self.zip.read('.journey-lunar-exit-fixture'))['test_only'])
        self.assertEqual(self.marker['map'], [96, 6])
        census = json.loads(self.zip.read('layouts.json'))
        self.assertEqual(census['connected_maps_checked'], 664)
        for name in (MOON, SEA):
            path = f'data/maps/{name}/map.json'
            self.assertEqual(census['input_sha256'][path], self.marker['prepared_sha256'][path])
            self.assertNotIn(name, {r['map'] for r in census['alternate_layouts']})
        for ed, run in self.runs.items():
            self.assertEqual((run['parent'], run['rom']), ROMS[ed])
            self.assertEqual(run['edition'], ed)
            self.assertEqual(run['elf'], '0542ade43bc3df79a41538f36527f66b653408225bce9eab964b9d5439a74d7a')
            self.assertEqual(run['template'], '92971ccd50594bf4f800a7f39c37a618faac9e0b1c2d9f32561574bf94cea86e')
            for layer in ('lunar-beach', 'lunar-exit-fixture'):
                self.assertEqual(run['markers'][layer], digest(self.zip.read('.journey-'+layer)))
            for name, expected in run['files'].items():
                self.assertEqual(digest(self.zip.read(ed+'/'+name)), expected)
            for key, expected in self.marker['art_sha256'].items():
                self.assertEqual(run['blocks'][key]['sha256'], expected)
            self.assertEqual(run['blocks'][MOON]['sha256'], digest(self.zip.read('praia.bin')))
            self.assertEqual(self.zip.read('panorama/'+ed+'.png'), self.zip.read('panorama/Normal.png'))

    def test_only_seven_sea_pixels_in_both_zooms(self):
        marker = self.zip.read('.journey-surf-pilots')
        self.assertEqual(digest(marker), V12_MARKER)
        header = ''
        for key, expected in json.loads(marker)['art_sha256'].items():
            raw = self.zip.read('v12/'+key+'.bin')
            self.assertEqual(digest(raw), expected)
            fmt = '<H' if key in ('sWorldTilemap', 'sWorldPalette') else '<B'
            values = ','.join(str(n) for n, in struct.iter_unpack(fmt, raw))
            header += key+'[] = {'+values+'}\n'
        for point, error in [((96, 34), 'outside unmarked sea'), ((96, 35), 'covers detail art')]:
            with self.assertRaisesRegex(ValueError, error):
                edit_atlas(header, set(), added={point})
        after, hashes = edit_atlas(header, set(), added=ADDED)
        self.assertEqual(hashes, self.marker['art_sha256'])
        self.assertEqual(len(array_values(after, 'sWorldTiles')), 9344)
        old, new = decode_atlas(header), decode_atlas(after)
        self.assertEqual(new.blue_pixels, old.blue_pixels | ADDED)
        self.assertIn((96, 37), new.blue_pixels)
        detail = bytearray(self.zip.read('v12/sWorldDetailPixels.bin'))
        for x, y in ADDED:
            for row in (2*y, 2*y+1):
                self.assertEqual(detail[row*old.width+x], 0x11)
                detail[row*old.width+x] = 0x22
        self.assertEqual(bytes(array_values(after, 'sWorldDetailPixels')), detail)
        donor = struct.unpack('<1089H', self.zip.read('Cave01.bin'))
        self.assertEqual(terrain(old.blue_pixels, lambda x, y: donor[y*33+x]), self.zip.read('praia.bin'))
        with self.assertRaises(ValueError):
            terrain(new.blue_pixels, lambda x, y: donor[y*33+x])
        # Preserve the two unapproved chart points and keep the offset measurable.
        shore = Counter(((761+i%53)//8, (241+i//53)//8) for i, word in enumerate(self.grid)
                        if word >> 12 == 3 and word != 0x30a9)
        self.assertEqual(sum(shore.values()), 161)
        self.assertEqual({p: n for p, n in shore.items() if new.pixel(p) == 1},
                         {(100, 31): 22, (100, 32): 29})

    def test_connected_surf_and_walkable_beach(self):
        for category, start, count in [(4, (10, 55), 342), (12, (34, 22), 162)]:
            cells = {(i%53, i//53) for i, w in enumerate(self.grid) if w >> 10 == category}
            self.assertEqual(len(cells), count)
            stack = [start]
            visited = set()
            while stack:
                x, y = stack.pop()
                if (x, y) in cells and (x, y) not in visited:
                    visited.add((x, y))
                    stack.extend([(x-1, y), (x+1, y), (x, y-1), (x, y+1)])
            self.assertEqual(visited, cells)
        self.assertEqual(self.grid[19*53+34], 0x30a9)
        self.assertEqual([x for x in range(53) if self.grid[55*53+x] == 0x112b], list(range(8, 14)))

    def battery(self, ed, name, expected):
        raw = self.zip.read(f'{ed}/{name}.sav')
        self.assertEqual(len(raw), 131072)
        block = latest_save_block(raw)
        self.assertEqual(struct.unpack_from('<hhBB', block), expected)
        self.assertEqual(struct.unpack_from('<H', block, 0x2198+2*0xdc)[0],
                         12 if name.startswith('v12-') else 13)
        return block[0x1e30:0x2198]

    def test_twelve_migrations_and_reef_stops(self):
        for ed, run in self.runs.items():
            old = json.loads(self.zip.read(ed+'/campanha.json'))
            self.assertEqual((old['edition'], old['rom']), (ed, run['parent']))
            self.assertEqual([row['x'] for row in old['cases']], list(range(1, 7)))
            self.assertEqual(old['cases'][2]['start'], ['JourneyRoute12Shipyard', 1, 0])
            trips = []
            for row in old['cases']:
                x = row['x']
                self.assertEqual(row['word'], 0x3ff)
                self.assertEqual(row['battery'], digest(self.zip.read(f'{ed}/v12-{x}.sav')))
                flags = [self.battery(ed, f'v{v}-{x}', (x, 0, 90, 0)) for v in (12, 13)]
                self.assertEqual(*flags)
                south = [SEA, x, 0, 0x112b]
                trips.append([south, [MOON, x+7, 55, 0x112b], south])
            self.assertCountEqual(run['cases'], trips)
            self.assertEqual(run['bumps'], [[MOON, x, 55, 0x112b, side, 0x1643]
                                            for x, side in [(8, 'left'), (13, 'right')]])

    def test_native_track_and_reloaded_locations(self):
        path = [(10, 55)]
        # Reconstruct the walk from turning points rather than the runner's button counts.
        for end in [(10, 50), (18, 50), (18, 42), (34, 42), (34, 20), (28, 20), (28, 12),
                    (29, 12), (29, 9), (39, 9), (39, 12), (40, 12), (40, 20), (34, 20),
                    (34, 42), (18, 42), (18, 50), (10, 50), (10, 55)]:
            while path[-1] != end:
                x, y = path[-1]
                path.append((x+(end[0] > x)-(end[0] < x), y+(end[1] > y)-(end[1] < y)))
        expected = [[MOON, x, y, self.grid[y*53+x]] for x, y in path[1:]]
        self.assertEqual(len(expected), 164)
        for ed, run in self.runs.items():
            trip = run['journey']
            self.assertEqual(trip['track'], expected)
            self.assertEqual((trip['hall'], trip['back']), ([14, 19], [34, 20]))
            self.assertEqual(run['port'], ['JourneyRoute12Shipyard', 1, 1, 0x112b])
            for label, (x, y) in dict(curva=(34, 42), praia=(34, 20), noroeste=(29, 11),
                                      nordeste=(39, 11), saida=(34, 20)).items():
                self.battery(ed, label, (x, y, 96, 6))
                self.assertEqual(trip['saves'][label], [MOON, x, y, self.grid[y*53+x]])
            for label, (x, y) in dict(curva=(99, 35), praia=(99, 32), nordeste=(100, 31),
                                      leste=(100, 32)).items():
                self.assertEqual(trip['charts'][label+'-atlas-1x'], [x, y, 0, 0, 0])
                self.assertEqual(trip['charts'][label+'-atlas-2x'], [x, y, 1, x-56, y-28])

    def test_three_cameras_match_for_each_tide_phase(self):
        for ed, run in self.runs.items():
            cameras = run['cameras']
            south = cameras['sul']
            self.assertEqual(len(south['words']), 120)
            self.assertEqual(len(south['phases']), 8)
            self.assertNotEqual(south['layout'], cameras['norte']['layout'])
            for side, top in [('sul', 8), ('norte', 24), ('retorno', 8)]:
                self.assertEqual(cameras[side]['words'], south['words'])
                self.assertEqual(cameras[side]['phases'], south['phases'])
                for phase, (_, _, pixels) in cameras[side]['phases'].items():
                    png = self.zip.read(f'{ed}/{side}-{phase[:8]}.png')
                    frame = Image.open(BytesIO(png)).convert('RGB')
                    self.assertEqual(frame.size, (240, 160))
                    strips = [frame.crop((left, top, right, top+128)).tobytes()
                              for left, right in [(0, 80), (144, 240)]]
                    self.assertEqual(digest(b''.join(strips)), pixels)

    def test_only_two_added_area_rows_and_visible_page_five(self):
        for ed, run in self.runs.items():
            prefix = f'{ed}/area/'
            report = json.loads(self.zip.read(prefix+'area.json'))
            self.assertEqual((report['edition'], report['version']), (ed, 13))
            self.assertEqual((report['rom_sha256'], report['elf_sha256']), (run['rom'], run['elf']))
            raw = self.zip.read(prefix+'locations.bin')
            self.assertEqual(digest(raw), report['table_sha256'])
            rows = list(struct.iter_unpack('<HHBBBB', raw))
            self.assertEqual([r for r in rows if r[1] == 0x6006],
                             [(s, 0x6006, 99, 35, 0, 4) for s in (456, 457)])
            with ZipFile(HERE/'pilotos/provas.zip') as old:
                unchanged = b''.join(struct.pack('<HHBBBB', *r) for r in rows if r[1] != 0x6006)
                self.assertEqual(unchanged, old.read(prefix+'v12/locations.bin'))
            for species in (320, 456, 457):
                case = report['cases'][str(species)]
                entries = [[x, y] for s, _, x, y, _, cap in rows if s == species and cap in (0, 4)]
                self.assertEqual(len(entries), 32 if species == 320 else 131)
                self.assertEqual(case['pages'], [entries[i:i+32] for i in range(0, len(entries), 32)])
                if species == 320:
                    self.assertEqual(case['navigation'], [[0, 0, 0]]*2 + [[0, i%32, 1] for i in range(33)])
                    continue
                self.assertEqual(case['pages'][4][2], [99, 35])
                self.assertEqual(case['navigation'], [[i, 0, 0] for i in (0, 1, 2, 3, 4, 0, 4)] +
                                 [[4, 0, 1], [3, 31, 1], [4, 0, 1], [4, 1, 1], [4, 2, 1]])
                for zoom, center in [(1, (107, 59)), (2, (120, 80))]:
                    name = f'{species}-{zoom}x.png'
                    png = self.zip.read(prefix+name)
                    self.assertEqual(digest(png), case['frames'][name]['sha256'])
                    self.assertEqual(Image.open(BytesIO(png)).convert('RGB').getpixel(center), (255, 214, 33))

    def test_native_wild_family_in_area_square_and_return_to_surf(self):
        directory = HERE/'lua/encontros'
        hashes = {'Normal': '32d641a597f9b58951054080301ec6febe4974e37bb6f0f25387596a3ef0fd85',
                  'Hard': '2b7c53c58495ca4b90ed695dd827ee5e6a029e8427fef9c98493dca39331041c'}
        for ed, run in self.runs.items():
            raw = (directory/f'{ed}.json').read_bytes()
            self.assertEqual(digest(raw), hashes[ed])
            events = json.loads(raw)
            self.assertEqual((events['edition'], events['rom'], events['elf']), (ed, run['rom'], run['elf']))
            self.assertEqual(events['owner'], [76, 18])
            self.assertEqual([c['opponent'] for c in events['cases']], [456, 457])
            for event in events['cases']:
                species = event['opponent']
                early = species == 456
                self.assertIs(event['placed'], early)
                self.assertEqual(event['badges'], [1, 1] if early else [8, 8])
                self.assertEqual((event['map'], event['flags'], event['outcome']), ([96, 6], 4, 4))
                seed = (HERE.parents[1]/'provas-ia2-gen1-4'/f'Route106-Luffy1-{ed}-atalho.sav').read_bytes() \
                    if early else self.zip.read(ed+'/curva.sav')
                self.assertEqual(digest(seed), event['seed'])
                steps = event['steps']
                self.assertGreater(len(steps), event['initial_repel'])
                self.assertEqual(steps[0], [34, 42])
                self.assertEqual({((761+x)//8, (241+y)//8) for x, y in steps + [event['end']]}, {(99, 35)})
                for (x, y), (xx, yy) in zip(steps, steps[1:]):
                    self.assertEqual((x, xx, abs(yy-y)), (34, 34, 1))
                dy = {'up': -1, 'down': 1}[event['last_input']]
                self.assertIn(event['end'], [steps[-1], [34, steps[-1][1]+dy]])
                for suffix in ('', '-surf'):
                    name = f'{ed}-{species}{suffix}.png'
                    png = (directory/name).read_bytes()
                    self.assertEqual(digest(png), event['frames'][name])
                    self.assertEqual(Image.open(BytesIO(png)).size, (240, 160))
