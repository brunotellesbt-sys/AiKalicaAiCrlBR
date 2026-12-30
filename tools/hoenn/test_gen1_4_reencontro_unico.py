"""Regressão da revisão C, inclusive o caso de quatro convites do #237."""
import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from story_rival_contract import HERO_NAMES, ROLES

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'mods/hoenn/gen1-4-reencontro-unico'
sys.path.insert(0, str(ROOT / 'tools/porymap'))
from campanha import Campaign

layer = run_path(str(MOD / 'montar.py'))
STOPS = {(37, 44, 53, 5), (0, 13, 12, 8), (37, 18, 13, 12), (37, 4, 16, 7)}


class Reunions(TestCase):
    def test_rom(self):
        for ed in ('Normal', 'Hard'):
            with self.subTest(edition=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
                old = layer['parent'](data, ed)
                self.assertEqual(layer['install'](old, ed), data)
                start, end = layer['START'], layer['END']
                self.assertEqual(data[:start], old[:start])
                self.assertNotEqual(data[start:end], old[start:end])
                self.assertEqual(data[end:], old[end:])
                # Examinar todas as tabelas, mesmo em mapas fora do roteiro.
                campaign = Campaign(data)
                found = {0x3EFD: [], 0x3EFC: [], 0x3EFB: []}
                for key in campaign.headers:
                    for obj in campaign.map(key)['object_events']:
                        for token in found:
                            if obj['graphics_id'] == f'OBJ_EVENT_GFX_{token}':
                                found[token].append((*key, obj['x'], obj['y']))
                self.assertCountEqual(found[0x3EFD], STOPS)
                self.assertCountEqual(found[0x3EFC], [(37, 0, 21, 24), (37, 37, 1, 16)])
                self.assertEqual(found[0x3EFB], [(0, 22, 1, 5)])

    def test_field(self):
        for ed in ('Normal', 'Hard'):
            proof = ROOT / 'Aqui/revisao-ia-c' / (ed + '.zip')
            data = rom_at_layer(ROOT, ed, MOD.name)
            parent = sha256(layer['parent'](data, ed)).hexdigest()
            with ZipFile(proof) as z, self.subTest(edition=ed):
                def load(name, final=False):
                    report = json.loads(z.read(name + '/run.json'))
                    self.assertEqual(report['rom'], sha256(data).hexdigest() if final else parent)
                    return report['etapas']

                for home, region in [('02', 1), ('10', 2), ('18', 0)]:
                    for hero in range(1, 5):
                        steps = load(f'perfis/{home}-{hero}')
                        self.assertEqual(steps[-1]['nome'], HERO_NAMES[ROLES[hero, region][1]])
                        self.assertTrue(all((s['heroi'], s['origem']) == (hero, region) for s in steps))
                        self.assertEqual([s['rival'] for s in steps[:4]], [[], [], [], []])
                        for i, expected in enumerate([None, 0, 1, 2, 3, None, 0]):
                            group = steps[4+4*i:8+4*i]
                            self.assertEqual([j for j, s in enumerate(group) if s['rival']],
                                             [] if expected is None else [expected])
                doors = load('acessos')
                self.assertEqual(len({s['caso'] for s in doors}), 48)
                self.assertEqual([s.get('pista') for s in doors], [33]*24 + [None]*24)
                street = {s['caso']: s for s in load('saffron')}
                for phase in ('sem-celadon', 'sem-fuji', 'antes-continue', 'hoenn-continue',
                              'apos-derrota-continue', 'apos-vitoria-continue', 'mais-uma'):
                    occupied = phase in ('hoenn-continue', 'apos-derrota-continue')
                    self.assertTrue(street[phase]['rua'])
                    self.assertTrue(all((n <= 8) == occupied for n in street[phase]['rua']))
                self.assertEqual([s['resultado'] for s in load('circuito') if 'resultado' in s],
                                 [1, 2, 1, 1, 1])
                for tag in ('antes', 'depois'):
                    rows = load(tag, tag == 'depois')
                    for mask in (0, 3, 4, 7):
                        scenes = [s for s in rows if s['caso'].startswith(f'21-{mask}-')
                                  and not s['caso'].endswith('-continue')]
                        expected = [True, True] if tag == 'antes' else [not mask & 1, bool(mask & 1)]
                        self.assertEqual([bool(s['local']) for s in scenes], expected)
                final = load('finais', True)
                self.assertEqual([s['pista'] for s in final if 'pista' in s], [48, 28, 49, 50])
                self.assertEqual([s['treinador'] for s in final if 'treinador' in s], [1325, 1324, 1326])
                self.assertEqual(final[-1]['reencontros'], 0x6D67)


if __name__ == '__main__':
    main()
