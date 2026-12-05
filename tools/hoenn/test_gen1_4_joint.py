"""The distributed ELF and GBA must describe exactly the same cartridge."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / 'mods/hoenn/gen1-4-joint'


class JointCartridgeTests(unittest.TestCase):
    def test_distributed_pair(self):
        manifest = json.loads((PACK / 'validation.json').read_bytes())
        self.assertEqual(set(manifest['editions']), {'Normal', 'Hard'})
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'candidates'
            subprocess.run([sys.executable, PACK / 'build.py', output], check=True, stdout=subprocess.PIPE)
            for edition, row in manifest['editions'].items():
                base = output / ('Pokemon-Journey-Gen1-4-' + edition)
                rom = base.with_suffix('.gba').read_bytes()
                elf = base.with_suffix('.elf').read_bytes()
                self.assertEqual(sha256(rom).hexdigest(), row['rom_sha256'])
                self.assertEqual(len(rom), 32 * 1024 * 1024)
                table, = struct.unpack_from('<I', elf, 28)
                size, count = struct.unpack_from('<HH', elf, 42)
                cursor = 0
                for i in range(count):
                    kind, offset, _, address, length = struct.unpack_from('<5I', elf, table + i * size)
                    if kind == 1 and length:
                        self.assertEqual(address, 0x08000000 + cursor)
                        self.assertEqual(memoryview(elf)[offset:offset + length], memoryview(rom)[cursor:cursor + length])
                        cursor += length
                self.assertEqual(cursor, len(rom))

    def test_replays_use_the_distributed_cartridge(self):
        editions = json.loads((PACK / 'validation.json').read_bytes())['editions']
        for edition, row in editions.items():
            with self.subTest(edition=edition), ZipFile(ROOT / 'Aqui/ia5-homologacao' / (edition + '.zip')) as archive:
                expected = row['rom_sha256']
                for name in archive.namelist():
                    if not name.endswith('.json') or name.startswith('origens/'):
                        continue
                    record = json.loads(archive.read(name))
                    actual = record.get('rom_sha256') or record.get('rom') or record.get('sha')
                    self.assertEqual(actual, expected, name)
                    if 'elf_sha256' in record:
                        self.assertEqual(record['elf_sha256'], row['elf_sha256'], name)
                cases = json.loads(archive.read('geografia/percursos.json'))['casos']
                self.assertEqual(len({case['arquivo'] for case in cases}), 14)
                for case in cases:
                    self.assertEqual(sha256(archive.read('origens/' + case['arquivo'])).hexdigest(), case['sha256'])
                hatching = json.loads(archive.read('tempo/resultado.json'))
                self.assertEqual(sha256(archive.read('creche/forward/egg.sav')).hexdigest(), hatching['save_sha256'])
                self.assertEqual(hatching['velocidade_texto'], 'FAST')
                pwt = json.loads(archive.read('pos-jogo/result.json'))['pwt']
                self.assertEqual((pwt['continue'], pwt['step']), ([11, 14], [10, 14]))
                for case in ('blocked', 'wild', 'caught'):
                    chapter = json.loads(archive.read(f'porygon/{case}/result.json'))
                    if case == 'blocked':
                        self.assertEqual(chapter['quest'], 0)
                    else:
                        self.assertEqual(chapter['stages'], list(range(9)))
                        self.assertEqual(chapter['original_encounter_visible'], case == 'wild')
