"""Campaign checks on the #228-based cartridges, independent of any later downloads."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import unittest
from zipfile import ZipFile

from PIL import Image

from atlas_surf_truth import reference_blue_pixels
from prepare_lunar_beach import POINTS
from test_lavender_save_migration import latest_save_block

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'mods/hoenn/gen1-4-lavender-lunar'
CHECK = run_path(str(PACK / 'check.py'))
EDITIONS = ('Normal', 'Hard')


class LunarCampaign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = ZipFile(CHECK['PROOF'])
        cls.addClassCleanup(cls.z.close)

    def read(self, ed, name):
        return json.loads(self.z.read(f'{ed}/{name}.json'))

    def test_patch_and_emulator_records_are_for_the_harden_pair(self):
        base = json.loads((PACK.parent / 'gen1-4-golpes-iniciais/rivais/manifest.json').read_bytes())
        for ed in EDITIONS:
            row = CHECK['metadata'](ed)
            self.assertEqual(row['parent_sha256'], base[ed]['rom_sha256'])
            self.assertEqual(sha256((PACK / f'{ed}.bps').read_bytes()).hexdigest(), row['bps_sha256'])
            CHECK['evidence'](ed, row['parent_sha256'], row['rom_sha256'])
            with self.assertRaisesRegex(ValueError, 'Unexpected parent'):
                CHECK['install'](b'wrong edition', ed, None)
            with self.assertRaisesRegex(ValueError, 'Incomplete lunar'):
                CHECK['evidence'](ed, row['parent_sha256'], base[ed]['rom_sha256'])

    def test_only_the_seven_new_surf_points_and_the_two_land_pixels(self):
        before = PACK.parent / 'gen1-4-surf-v12/mapa.png'
        after = PACK / 'mapa.png'
        self.assertEqual(reference_blue_pixels(after), reference_blue_pixels(before) | POINTS)
        with Image.open(before) as a, Image.open(after) as b:
            self.assertEqual(a.size, b.size)
            changed = {(x//5, y//5) for y in range(a.height) for x in range(a.width)
                       if a.getpixel((x, y)) != b.getpixel((x, y))}
            self.assertEqual(changed, POINTS | {(100, 31), (100, 32)})

    def test_all_six_columns_both_ways_and_a_complete_walk(self):
        for ed in EDITIONS:
            coast = self.read(ed, 'surf/percurso')
            for name, digest in coast['files'].items():
                self.assertEqual(sha256(self.z.read(f'{ed}/surf/{name}')).hexdigest(), digest)
            self.assertEqual(sorted(s[0][1] for s in coast['cases']), list(range(1, 7)))
            for south, north, back in coast['cases']:
                self.assertEqual(south, ['JourneyAtlasSea000', south[1], 0, 0x112B])
                self.assertEqual(south, back)
                self.assertEqual(north, ['JourneyAtlasMoonBeach', south[1]+7, 55, 0x112B])
            self.assertEqual([r[-2:] for r in coast['bumps']], [['left', 0x1643], ['right', 0x1643]])
            self.assertEqual(coast['port'], ['JourneyRoute12Shipyard', 1, 1, 0x112B])
            walk = coast['journey']
            self.assertEqual((walk['hall'], walk['back']), ([14, 19], [34, 20]))
            self.assertEqual([s[1:3] for s in walk['track'][-1:]], [[10, 55]])
            for label, xy in [('curva', [99, 35]), ('praia', [99, 32]),
                              ('leste', [100, 32]), ('nordeste', [100, 31])]:
                for scale in (1, 2):
                    self.assertEqual(walk['charts'][f'{label}-atlas-{scale}x'][:3], [*xy, scale-1])
            cams = coast['cameras']
            for key, count in [('words', 120), ('phases', 8)]:
                self.assertEqual(len(cams['sul'][key]), count)
                for side in ('norte', 'retorno'):
                    self.assertEqual(cams['sul'][key], cams[side][key])

    def test_save_positions_flags_and_geometry_versions(self):
        for ed in EDITIONS:
            for x in range(1, 7):
                a, b = [latest_save_block(self.z.read(f'{ed}/surf/v{v}-{x}.sav')) for v in (12, 13)]
                self.assertEqual(a[0x1e30:0x2198], b[0x1e30:0x2198])
                for block, v in [(a, 12), (b, 13)]:
                    self.assertEqual(unpack_from('<hhBB', block), (x, 0, 90, 0))
                    self.assertEqual(unpack_from('<H', block, 0x2198 + 2*0xdc), (v,))
            saves = self.read(ed, 'portas/portas')['saves']
            self.assertEqual(sum(s['version'] == 12 for s in saves.values()), 12)
            for name, state in saves.items():
                self.assertEqual(state['after'], 13)
                if name not in {'praia', 'noroeste', 'nordeste', 'saida', 'curva'}:
                    self.assertEqual(state['returned'], [state['room'], state['position']])

    def test_lobby_orders_gate_garden_and_real_marker_background(self):
        for ed in EDITIONS:
            doors = self.read(ed, 'portas/resultado')
            self.assertEqual([[r['dex'] for r in p['captures']] for p in doors['paths']],
                             [[488, 491], [491, 488], [492]])
            self.assertEqual([p['outside'] for p in doors['paths']], [[34, 20], [34, 20], [20, 18]])
            self.assertEqual([p['area'] for p in doors['paths']], [[99, 32], [99, 32], [182, 72]])
            self.assertEqual({s['dex'] for s in doors['legacy']}, {488, 491, 492})
            self.assertEqual([s['x'] for s in doors['old_border']], list(range(1, 7)))
            self.assertEqual(doors['locked'], {str(n): dict(hoenn=7, kanto=8, resultado='mensagem de bloqueio')
                                               for n in (488, 491, 492)})
            for key, row in self.read(ed, 'portas/portas')['area_views'].items():
                if key.startswith('492'):
                    continue
                scale = int(key[-2])
                left, top = row[2:4]
                with Image.open(BytesIO(self.z.read(f'{ed}/portas/{key}-fundo.png'))) as frame:
                    for u, v in ([(100, 31), (100, 32)] if scale == 1 else [(201, 63), (201, 64)]):
                        self.assertEqual(frame.getpixel((8+u-left*scale, 24+v-top*scale)), (24, 115, 0))

    def test_encounters_and_visible_area_marks(self):
        for ed in EDITIONS:
            dex = self.read(ed, 'dex/dex')
            self.assertEqual(sum(dex['counts']), 977)
            battles = self.read(ed, 'surf/encontros')['battles']
            self.assertEqual([r['opponent'] for r in battles], [456, 457])
            for battle in battles:
                self.assertEqual((battle['map'], battle['flags'], battle['outcome']), ([96, 6], 4, 4))
                menu = dex['menus'][str(battle['opponent'])]
                self.assertEqual(menu['paginas'], [32, 32, 32, 32, 3])
                self.assertEqual((menu['passos_zoom'], menu['centros_conferidos']), (262, 131))
                for name, digest in battle['frames'].items():
                    self.assertEqual(sha256(self.z.read(f'{ed}/surf/{name}')).hexdigest(), digest)
