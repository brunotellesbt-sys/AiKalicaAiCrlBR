"""Check the original #248 replay and the same routes after integrating #247."""
import json
import unittest
from zipfile import ZipFile

from water_path_saves import (ARCHIVE_HASH, CASES, FLAGS, PAYLOAD, PROOFS, ROOT, WATER,
                              check_avatar, digest, slots)

PAIR = {
    'Normal': 'd3824dfb658d2580fa896e433e0c93990c93056e5307f9f2fa9400e0e2da01e5',
    'Hard': 'fb28c8501f4d0aeb8e24a6c0112fdd2c292e9913701c695d32574f623b0f4683',
}
EVIDENCE = PROOFS.parent.parent / 'candidata-248/provas.zip'


class Candidate248(unittest.TestCase):
    pair = PAIR
    evidence = EVIDENCE
    evidence_sha = 'beb4549e816af469ca3ba45da155512026e29680dfcd31a6af4b8bc211002158'

    @classmethod
    def setUpClass(cls):
        cls.z = ZipFile(cls.evidence)
        cls.addClassCleanup(cls.z.close)

    def test_all_old_batteries_restore_the_right_mode_and_resave(self):
        self.assertEqual(digest(self.evidence.read_bytes()), self.evidence_sha)
        report = json.loads(self.z.read('retomadas/resumo.json'))
        self.assertEqual((report['archive'], report['shore'], report['failures']), (ARCHIVE_HASH, 248, 0))
        with ZipFile(PROOFS) as old:
            for ed, rom in self.pair.items():
                edition = report['editions'][ed]
                self.assertEqual(edition['rom'], rom)
                self.assertEqual(len(edition['cases']), 18)
                for name, (start, point, _) in CASES.items():
                    for key, xy in (('continue', point), ('retorno', start)):
                        entry = edition['cases'][name + '/' + key]
                        self.assertNotIn('failure', entry)
                        prefix = f'{ed}/{name}/{key}'
                        original = old.read(prefix + '.sav')
                        self.assertEqual(digest(original), entry['source'])
                        mode = 8 if xy in WATER else 1
                        word = 0x112b if mode == 8 else (0x3134 if xy == (18, 18) else 0x3011)
                        for state, frame in (('first', 'primeiro'), ('after', 'segundo')):
                            item = entry[state]
                            self.assertTrue(item['unlocked'])
                            self.assertEqual((item['map'], item['xy'], item['mode'], item['word'],
                                              item['height'], item['geometry']),
                                             ([37, 56], list(xy), mode, word, word >> 12, 13))
                            pic = self.z.read(f'retomadas/{prefix}/{frame}.png')
                            self.assertEqual(item['frame'], digest(pic))
                        saved = self.z.read(f'retomadas/{prefix}/novo.sav')
                        self.assertEqual(entry['save'], digest(saved))
                        backup, current = slots(saved)
                        self.assertTrue(slots(original)[1] == backup)
                        self.assertEqual(backup[1][PAYLOAD:][FLAGS], current[1][PAYLOAD:][FLAGS])
                        check_avatar(current[1][PAYLOAD:], xy, mode, word >> 12)

    def test_independent_walk_block_prompt_and_return(self):
        for ed, rom in self.pair.items():
            replay = json.loads(self.z.read(f'travessias/{ed}/registro.json'))
            self.assertEqual(replay['rom'], rom)
            for name, (start, point, _) in CASES.items():
                for label, xy in (('continue', point), ('retorno', start)):
                    key = name + '/' + label
                    row = replay['cases'][key]
                    raw = self.z.read(f'retomadas/{ed}/{key}/novo.sav')
                    self.assertEqual(row['source'], digest(raw))
                    track = row['track']
                    shore = [15, 8] if xy[0] <= 17 else [18, 19]
                    water = [shore[0] + 1, shore[1]]
                    self.assertEqual(len(track), 6)
                    for step in track:
                        image = self.z.read(f"travessias/{ed}/{key}/{step['label']}.png")
                        self.assertEqual(digest(image), step['sha256'])
                    for endpoint in (track[0], track[-1]):
                        self.assertEqual((endpoint['xy'], endpoint['mode']), (list(xy), 8 if xy in WATER else 1))
                    steps = {s['label']: s for s in track}
                    for action in ('bloqueio', 'desembarque'):
                        self.assertEqual((steps[action]['xy'], steps[action]['mode']), (shore, 1))
                    stop = steps['bloqueio']['inputs']
                    self.assertEqual(row['inputs'][stop - 1], [16, 60, 42])
                    self.assertEqual(row['inputs'][stop + 1][0], 1)
                    self.assertEqual((steps['surf']['xy'], steps['surf']['mode'], steps['surf']['word']),
                                     (water, 8, 0x112a))

    def test_pallet_step_after_continue_and_three_port_returns(self):
        for ed, rom in self.pair.items():
            report = json.loads(self.z.read(f'portos/{ed}/registro.json'))
            self.assertEqual((report['rom'], report['pallet']), (rom, 248))
            for name, quay, xy in (('JourneyPalletTownPortLodge', [37, 0], [18, 24]),
                                   ('JourneyCinnabarSailorsLodge', [37, 8], [7, 15]),
                                   ('JourneyRoute12SailorsLodge', [76, 17], [11, 41])):
                row = report['ports'][name]
                states = {s['label']: s for s in row['track']}
                for label in ('saida', 'cais', 'fim'):
                    self.assertEqual((states[label]['map'], states[label]['xy'], states[label]['mode']),
                                     (quay, xy, 1))
                for label, sha in row['saves'].items():
                    raw = self.z.read(f'portos/{ed}/{name}/{label}.sav')
                    self.assertEqual(digest(raw), sha)
                    block = slots(raw)[1][1][PAYLOAD:]
                    self.assertEqual(block[0x15fb] & 15, states[label]['elevation'])
                    self.assertEqual(block[0x15f5], {1: 243, 8: 245}[states[label]['mode']])
                if quay == [37, 0]:
                    for label, elevation in (('surf-tabua', 1), ('pe-tabua', 3)):
                        self.assertEqual((states[label]['xy'], states[label]['elevation']), ([18, 25], elevation))
                    self.assertEqual(states['passagem-0']['xy'], [13, 27])
                    self.assertEqual((states['grama']['xy'], states['grama']['word']), ([13, 27], 0x3001))
                    self.assertEqual(states['retorno-0']['xy'], [13, 26])


class Integrated248(Candidate248):
    evidence = ROOT / 'Aqui/provas-ia2-gen1-4/alerta-234/retomadas-249.zip'
    evidence_sha = '2238243768c2d79c2e1494e8632157d1bf459a6fa669077278ac0c6989ee0876'
    manifest = ROOT / 'mods/hoenn/gen1-4-pallet-rota115/manifest.json'
    pair = {ed: row['rom_sha256'] for ed, row in json.loads(manifest.read_bytes()).items()}
