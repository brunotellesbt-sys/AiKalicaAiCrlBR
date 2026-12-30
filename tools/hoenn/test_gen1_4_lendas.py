"""Regressão dos cinco capítulos e das viagens pelo porto de Lilycove."""

from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from gen1_4_stability import MAP_DATA, check_battles

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'mods/hoenn/gen1-4-lendas'
build = run_path(str(MOD / 'montar.py'))
Campaign = build['Campaign']


class LegendaryChapters(TestCase):
    def test_objects_and_scripts(self):
        self.assertGreaterEqual(MAP_DATA[1], build['LIMIT'])
        artifacts = json.loads((MOD / 'manifest.json').read_bytes())
        self.assertFalse(any('layouts/' in f for f in artifacts['arquivos']))
        for edition in ('Normal', 'Hard'):
            with self.subTest(edition=edition):
                new = rom_at_layer(ROOT, edition, MOD.name)
                old = build['parent'](new, edition)
                self.assertEqual(build['install'](old, edition), new)
                self.assertFalse(any(old[build['CODE'] : build['LIMIT']]))
                check_battles(new)
                game, base = Campaign(new), Campaign(old)
                for key in {a[1] for a in build['ACTORS']}:
                    before, after = base.map(key), game.map(key)
                    cast = [a for a in build['ACTORS'] if a[1] == key]
                    objects = after['object_events']
                    self.assertEqual(objects[: -len(cast)], before['object_events'])
                    self.assertEqual(len({o['journey_local_id'] for o in objects}), len(objects))
                    for field in ('warp_events', 'bg_events', 'coord_events'):
                        self.assertEqual(before[field], after[field])
                    self.assertEqual(base.layout(base.lids[key])[1], game.layout(game.lids[key])[1])
                    for actor, obj in zip(cast, objects[-len(cast) :], strict=True):
                        self.assertEqual((obj['x'], obj['y']), actor[2:4])
                        script = int(obj['script'].split('_')[-1], 16) - 0x08000000
                        self.assertTrue(build['SCRIPTS'] <= script < build['TABLES'])
                        self.assertEqual(new[script], 0x6A)
                # Only a text pointer can change in the existing Mossdeep event.
                a, b = 0x4E9900, 0x4E9F80
                diff = [i for i in range(a, b) if old[i] != new[i]]
                self.assertLess(max(diff) - min(diff), 4)
                self.assertEqual(new.count(build['dialogue']("One pulse. Two. Three.")[:-1]), 1)

    def test_saved_runs(self):
        orders = set()
        for ed in ('Normal', 'Hard'):
            with ZipFile(MOD / 'provas' / f'{ed}.zip') as archive:
                run = json.loads(archive.read('teste.json'))
                new = rom_at_layer(ROOT, ed, MOD.name)
                self.assertEqual(run['depois'], sha256(new).hexdigest())
                self.assertEqual(run['antes'], sha256(build['parent'](new, ed)).hexdigest())
                self.assertEqual(run['continue_corda'], [0x3102, 0, 0, 0, 0])
                for scene, dex in (
                    ('amalia', [243]),
                    ('keeper', [244]),
                    ('amalia_2', [245, 250]),
                    ('sketch', [380, 381]),
                ):
                    location, graphics = run['aparições'][scene]
                    self.assertEqual(location, [0, 5] if scene == 'sketch' else [37, 46])
                    self.assertEqual(sorted(g - 0x4000 for g in graphics if g >= 0x4000), dex)
                self.assertEqual(run['itens'], {'728': 1, '730': 1, '731': 1})
                self.assertEqual(run['viagens'], [[26, 56], [26, 9], [26, 59]])
                self.assertEqual(run['final'], [0x3103, 0x3203, 0x3308, 0x3401, 0x3504])
                self.assertEqual(
                    run['elenco'], {'1': [2, 3, 4], '2': [1, 4, 3], '3': [4, 1, 2], '4': [3, 2, 1]}
                )
                orders.update(tuple(seq) for seq in run['ordens'])
                for name in ('corda.sav', 'desfechos.sav'):
                    self.assertEqual(len(archive.read(name)), 131072)
                for name, *_ in build['ACTORS']:
                    self.assertIn(f'originais/{name}-antes.png', archive.namelist())
        self.assertEqual(orders, set(permutations(range(3))))
