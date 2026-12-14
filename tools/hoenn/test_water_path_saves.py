"""Reproduce the historical bug, without certifying a candidate that still has it."""
from io import BytesIO
import json
import unittest
from zipfile import ZipFile

from PIL import Image

from water_path_saves import (ARCHIVE_HASH, CASES, EDITIONS, FLAGS, PAYLOAD, PROOFS,
                              ROOT, check_avatar, digest, slots)

SEEDS = ROOT / 'Aqui/alerta-visual-234/ia1/v13/water-path.zip'
SILPH = ROOT / 'mods/hoenn/gen1-4-ocupacao-silph/manifest.json'
DIRECTIONS = {'L': (-1, 0, 32), 'R': (1, 0, 16), 'U': (0, -1, 64),
              'D': (0, 1, 128), 'S': (1, 0, 16)}
TILES = {(15, 8): 0x0011, (18, 19): 0x0009, (15, 7): 0x3011, (15, 9): 0x4011,
         (18, 18): 0x3134, (18, 20): 0x4011, (17, 8): 0x112b, (20, 19): 0x112b}


class WaterPathHistory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = ZipFile(PROOFS)
        cls.addClassCleanup(cls.proof.close)
        cls.seeds = ZipFile(SEEDS)
        cls.addClassCleanup(cls.seeds.close)

    def records(self):
        for edition in EDITIONS:
            for name in CASES:
                folder = f'{edition}/{name}/'
                yield edition, name, folder, json.loads(self.proof.read(folder + 'registro.json'))

    def test_archive_and_both_cartridges(self):
        self.assertEqual(digest(PROOFS.read_bytes()), ARCHIVE_HASH)
        self.assertEqual(digest(SEEDS.read_bytes()),
                         'e68d3d38801266d022e289667f3609e6686a11d6d8a65e5497960f3bf888a1fd')
        manifest = json.loads(SILPH.read_bytes())
        self.assertEqual(len(self.proof.namelist()), len(set(self.proof.namelist())))
        for ed, _, folder, row in self.records():
            self.assertEqual((row['edition'], row['rom']), (ed, manifest[ed]['rom_sha256']))
            for t in row['track']:
                frame = self.proof.read(folder + t['label'] + '.png')
                self.assertEqual(digest(frame), t['sha256'])
                with Image.open(BytesIO(frame)) as im:
                    self.assertEqual((im.format, im.size), ('PNG', (240, 160)))
                    im.verify()

    def test_menu_save_preserves_backup_and_campaign(self):
        for ed, name, folder, row in self.records():
            start, point, mode = CASES[name]
            x, y = start
            seed = self.seeds.read(f'{ed}/agua-{x}-{8 if x == 15 else 19}-{y}.sav')
            self.assertEqual(row['seed'], digest(seed))
            prior = slots(seed)[1]
            flags = bytearray(prior[1][PAYLOAD:][FLAGS])
            for label, key, xy, state in (('continue', 'first', point, mode),
                                           ('retorno', 'final', start, 1)):
                raw = self.proof.read(folder + label + '.sav')
                self.assertEqual(digest(raw), row[key])
                backup, current = slots(raw)
                self.assertTrue(backup == prior, folder + label)
                block = current[1][PAYLOAD:]
                check_avatar(block, xy, state, TILES[xy] >> 12)
                if label == 'retorno' and name in ('terra-18', 'terra-20'):
                    # Scott's PokéNav call at (19,18) consumes exactly flag 0x72.
                    self.proof.read(folder + 'volta-2-dialogo.png')
                    self.assertEqual(flags[14], 0x35)
                    flags[14] = 0x31
                self.assertEqual(block[FLAGS], flags, folder + label)
                prior = current

    def test_controls_and_surf_changes_match_every_step(self):
        for _, name, folder, row in self.records():
            start, point, mode = CASES[name]
            track = iter(row['track'])
            last = next(track)
            self.assertEqual((last['label'], last['xy'], last['mode'], last['inputs']),
                             ('inicio', list(start), 1, 0))
            for leg, route, stop, target, state in (
                    ('ida', row['outward'], 'continue', point, mode),
                    ('volta', row['back'], 'retorno', start, 1)):
                self.assertEqual(route.count('S'), int(leg == 'ida' and mode == 8))
                for i, action in enumerate(route):
                    dx, dy, button = DIRECTIONS[action]
                    x, y = last['xy']
                    step = next(track)
                    self.assertEqual(step['label'], f'{leg}-{i}')
                    self.assertEqual(step['xy'], [x + dx, y + dy])
                    xy = tuple(step['xy'])
                    if xy in TILES:
                        self.assertEqual(step['word'], TILES[xy])
                    keys = [k for k, _, _ in row['inputs'][last['inputs']:step['inputs']]]
                    self.assertEqual(keys[0], button)
                    if action == 'S':
                        self.assertEqual(keys[1:3], [1, 1])
                        self.proof.read(folder + 'pergunta.png')
                    surfing = action == 'S' or last['mode'] == 8
                    if leg == 'volta' and xy in ((15, 7), (18, 18)):
                        surfing = False
                    self.assertEqual(step['mode'], 8 if surfing else 1)
                    last = step
                after = next(track)
                keys = [k for k, _, _ in row['inputs'][last['inputs']:after['inputs']]]
                self.assertEqual((keys[0], keys[-3:]), (8, [1, 1, 1]))
                self.assertEqual((after['label'], tuple(after['xy']), after['mode']),
                                 (stop, target, state))
                for key in ('word', 'mode', 'xy'):
                    self.assertEqual(after[key], last[key])
                last = after
            self.assertIsNone(next(track, None))
            self.assertEqual(last['inputs'], len(row['inputs']))

    def test_wrong_mode_at_same_position_and_corrupt_sector_are_rejected(self):
        raw = bytearray(self.proof.read('Normal/pe-7/continue.sav'))
        with self.assertRaisesRegex(ValueError, 'sprite'):
            check_avatar(slots(raw)[1][1][PAYLOAD:], (17, 8), 8, 1)
        raw[0] ^= 1
        with self.assertRaisesRegex(ValueError, 'sector'):
            slots(raw)
