"""Regression for issue #238. Run without needing the emulator or ARM compiler."""
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
import unittest

from gen1_4_downloads import CURRENT

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT/'mods/hoenn/gen1-4-chamada-portos'
PROOF = ROOT/'Aqui/ia6-kanto/chamada-portos'
MODULE = run_path(str(PACK/'montar.py'))


class PortCalls(unittest.TestCase):
    def test_arrival_requires_call(self):
        manifest = json.loads((PACK/'manifest.json').read_bytes())
        pointer, header = MODULE['pointer'], MODULE['map_header']
        begin, hook = MODULE['START'], MODULE['HOOK']
        for ed, row in manifest.items():
            data = (ROOT/'roms'/f'Pokemon-Journey-Gen1-4-{ed}.gba').read_bytes()
            self.assertEqual(data[hook:hook+4], MODULE['thumb_bl'](hook,begin))
            pos = begin + row['code_size']
            self.assertEqual(MODULE['sha'](data[begin:pos]), row['code_sha256'])
            old = bytearray(data)
            old[hook:hook+4] = bytes.fromhex('00f008f8')
            for i, (_, mid, tile, _, _) in enumerate(MODULE['SITES']):
                events = pointer(data, header(data,mid)+4)
                start = pointer(data, events+4)
                slots = [a for a in range(start,start+24*data[events],24)
                         if data[a+1:a+3] == bytes.fromhex('fd3e')]
                self.assertEqual(len(slots), 1)
                actor, = slots
                self.assertEqual(data[actor+4:actor+8], MODULE['half'](*tile))
                entry = pointer(data, actor+16)
                self.assertEqual(data[entry:entry+5], b'\x05'+MODULE['address'](pos))
                old[entry:entry+5] = bytes.fromhex('6a5a233d81')
                script = MODULE['script'](pos, data[actor], MODULE['DESKS'][i])
                self.assertEqual(data[pos:pos+len(script)], script)
                summon = bytes.fromhex('16 0d 80 cb 6d 55')
                self.assertEqual(script.count(summon), 1)
                self.assertLess(script.index(bytes.fromhex('09 05 68 21 0d 80 00 00 06 01')),
                                script.index(summon))
                pos += len(script)
            old[begin:pos] = bytes(pos-begin)
            if ROOT/CURRENT == PACK/'manifest.json':
                # Undo only the dispatcher, the four jumps and the new payload.
                self.assertEqual(MODULE['sha'](old), row['parent_sha256'])
                self.assertEqual(MODULE['install'](bytes(old), ed), data)
                with self.assertRaises(ValueError):
                    MODULE['install'](data, ed)

    @unittest.skipUnless(ROOT/CURRENT == PACK/'manifest.json', 'Historical replay uses the #238 pair.')
    def test_port_batteries(self):
        subprocess.run([sys.executable, '-BS', PROOF/'conferir.py'], cwd=ROOT, check=True)


if __name__ == '__main__':
    unittest.main()
