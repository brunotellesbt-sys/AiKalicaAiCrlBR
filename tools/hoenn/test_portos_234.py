"""The v10 lodge saves must exercise both layers of the actual #245 piers."""
import json
from struct import unpack_from
import unittest
from zipfile import ZipFile

from water_path_saves import EDITIONS, PAYLOAD, ROOT, digest, slots

IA3 = ROOT / 'Aqui/provas-gen1-4/ia3'
PORTS = {
    'JourneyPalletTownPortLodge': (38, [37, 0], [18, 24], 41, 7),
    'JourneyCinnabarSailorsLodge': (29, [37, 8], [7, 15], 47, 6),
    'JourneyRoute12SailorsLodge': (19, [76, 17], [11, 41], 45, 5),
}


class PortHistory(unittest.TestCase):
    def test_legacy_doors_surf_and_menu_saves(self):
        archive = IA3 / 'portos-234/provas.zip'
        self.assertEqual(digest(archive.read_bytes()),
                         '2481e5e513308b11ef68079d7c6f57235c5e83ac7813cd42e4ef6918a1bde1c8')
        manifest = json.loads((ROOT / 'mods/hoenn/gen1-4-ocupacao-silph/manifest.json').read_bytes())
        with ZipFile(archive) as proof, ZipFile(IA3 / 'lavender-v10/baterias-v10.zip') as v10:
            for ed in EDITIONS:
                report = json.loads(proof.read(ed + '/registro.json'))
                self.assertEqual((report['edition'], report['rom']), (ed, manifest[ed]['rom_sha256']))
                self.assertEqual(set(report['ports']), set(PORTS))
                for name, row in report['ports'].items():
                    prefix = f'{ed}/{name}'
                    self.assertEqual(row['source'], digest(v10.read(prefix + '.sav')))
                    lodge, quay, xy, terminal, count = PORTS[name]
                    self.assertEqual(len(row['saves']), count)
                    states = {s['label']: s for s in row['track']}
                    self.assertEqual(len(states), len(row['track']))
                    self.assertEqual(states['legado']['map'], [76, lodge])
                    for label in ('entrada', 'terminal'):
                        self.assertEqual(states[label]['map'], [76, terminal])
                        self.assertEqual(states[label]['xy'], [11, 14])
                    for label in ('saida', 'volta', 'cais', 'fim'):
                        self.assertEqual((states[label]['map'], states[label]['xy'], states[label]['mode']),
                                         (quay, xy, 1))
                    self.assertEqual(states['embarque']['mode'], 8)
                    prior = None
                    for label, state in states.items():
                        frame = proof.read(f'{prefix}/{label}.png')
                        self.assertEqual(digest(frame), state['sha256'])
                        self.assertTrue(state['unlocked'])
                        self.assertEqual(state['geometry'], 13)
                        if label not in row['saves']:
                            continue
                        raw = proof.read(f'{prefix}/{label}.sav')
                        self.assertEqual(digest(raw), row['saves'][label])
                        backup, current = slots(raw)
                        if prior is not None:
                            self.assertTrue(backup == prior)
                        block = current[1][PAYLOAD:]
                        self.assertEqual(unpack_from('<HHBB', block), (*state['xy'], *state['map']))
                        self.assertEqual(block[0x15f5], {1: 243, 8: 245}[state['mode']])
                        self.assertEqual(block[0x15fb] & 15, state['elevation'])
                        prior = current
                    self.assertEqual(len(row['saves'].keys() & states.keys()), count)

    def test_same_coordinates_require_two_distinct_elevations(self):
        with ZipFile(IA3 / 'portos-234/provas.zip') as proof:
            for ed in EDITIONS:
                ports = json.loads(proof.read(ed + '/registro.json'))['ports']
                for name, tile, xy, word in (
                        ('JourneyPalletTownPortLodge', 'tabua', [18, 25], 0xf305),
                        ('JourneyCinnabarSailorsLodge', 'apoio', [8, 15], 0xf3f9)):
                    row = ports[name]
                    states = {s['label']: s for s in row['track']}
                    for prefix, mode, height in (('surf-', 8, 1), ('pe-', 1, 3)):
                        point = states[prefix + tile]
                        self.assertIn(prefix + tile, row['saves'])
                        self.assertEqual((point['xy'], point['word'], point['mode'], point['elevation']),
                                         (xy, word, mode, height))
                    if tile == 'tabua':
                        for key in ('bloqueio', 'bloqueio-retorno'):
                            self.assertEqual(states[key]['xy'], [13, 26])
                            self.assertEqual(row['inputs'][states[key]['inputs'] - 1], [128, 60, 42])
                    else:
                        self.assertEqual(states['rampa-1']['xy'], [9, 16])
                        self.assertEqual(states['rampa-1']['mode'], 1)
