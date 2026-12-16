"""Independent comparison of the #253 batteries against the #254 candidate."""
import json
from pathlib import Path
from struct import unpack_from
import sys
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]/'tools/hoenn'))
from water_path_saves import PAYLOAD, digest, slots

CANDIDATE = {'Normal': '318566bf4b0aa8067c58d0f79d7294f17d7a2ea36beddb2a674df630ee73ce86',
             'Hard': '79d0515ecb4591748bba4e2f99c1d00609a158a2fcc82c368c6a15a011a4ace3'}


class Coast254(unittest.TestCase):
    def test_same_candidate_refuses_all_four_river_starts(self):
        self.assertEqual(digest((HERE/'costa-254.zip').read_bytes()),
                         'fe40d524b2d5e31242e2cfabd5fbadef4afc9029a3b50f70cb5aa53d9d7167f8')
        with ZipFile(HERE/'costa-254.zip') as new:
            errors = new.read('ligacao.txt').decode().splitlines()
            self.assertEqual(len(errors), 4)
            for ed in CANDIDATE:
                for case in ('sem', 'com'):
                    self.assertIn(f"{ed}/{case} – ValueError('Rota 114 (0,16) sem conexão a oeste')", errors)
                    for frame in ('inicio', 'oeste'):
                        self.assertTrue(new.read(f'ligacao/{ed}/{case}/{frame}.png').startswith(b'\x89PNG'))

    def test_legacy_batteries_and_following_menu_saves(self):
        with ZipFile(HERE/'provas.zip') as base, ZipFile(HERE/'costa-254.zip') as new:
            for ed, sha in CANDIDATE.items():
                data = json.loads(new.read(ed+'/resumo.json'))
                self.assertEqual(data['rom'], sha)
                self.assertEqual(data['manifest'], '7b4250ad510960a0bdf64aa47e6a5ff503b8878b46ebc87e2b8bba5196cdfcce')
                self.assertEqual(len(data['cases']), 12)
                for case in ('sem', 'com', 'mar'):
                    before = json.loads(base.read(f'{ed}/{case}/percurso.json'))
                    for label, position in before['saves'].items():
                        key = case+'/'+label
                        result = data['cases'][key]
                        seed = base.read(f'{ed}/{key}.sav')
                        self.assertEqual(digest(seed), result['seed'])
                        self.assertEqual(before['track'][position[-1]][:6], result['track'][0][:6])
                        for file, expected in result['files'].items():
                            self.assertEqual(digest(new.read(f'{ed}/{key}/{file}')), expected)
                        last = slots(seed)[1]
                        expected_names = list(before['saves']) if key == 'mar/mar' else [label]
                        self.assertEqual(list(result['saves']), expected_names)
                        for save in expected_names:
                            g, m, x, y, mode, j = result['saves'][save]
                            self.assertEqual(before['saves'][save][:5], [g, m, x, y, mode])
                            self.assertEqual(result['track'][j-1][:6], result['track'][j][:6])
                            backup, current = slots(new.read(f'{ed}/{key}/{save}.sav'))
                            self.assertEqual(backup, last)
                            block = current[1][PAYLOAD:]
                            self.assertEqual(unpack_from('<HHBB', block), (x, y, g, m))
                            self.assertEqual(block[0x15f5], 245 if mode == 8 else 243)
                            self.assertEqual(block[0x15fb] & 15, 1 if mode == 8 else 3)
                            last = current

    def test_whole_sea_route_from_an_old_battery(self):
        with ZipFile(HERE/'provas.zip') as base, ZipFile(HERE/'costa-254.zip') as new:
            for ed in CANDIDATE:
                old = json.loads(base.read(ed+'/mar/percurso.json'))
                now = json.loads(new.read(ed+'/resumo.json'))['cases']['mar/mar']
                self.assertEqual(now['atlas'], old['atlas'])
                self.assertEqual(len(now['steps']), 624)
                self.assertEqual([t[:6] for t in now['track'][1:]], [t[:6] for t in old['track']])
                self.assertEqual(now['steps'], [[d, j+1] for d, j in old['steps']])
                for direction, j in now['steps']:
                    key = now['inputs'][now['track'][j-1][-1]][0]
                    self.assertEqual(key, {'U': 64, 'D': 128, 'L': 32, 'R': 16}[direction])
