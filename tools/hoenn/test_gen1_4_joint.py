"""The distributed ELF and GBA must describe exactly the same cartridge."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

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
