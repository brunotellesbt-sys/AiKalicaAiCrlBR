"""Regression for issue #238. Run without needing the emulator or ARM compiler."""
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from gen1_4_downloads import CURRENT, rom_at_layer
from verify_gen1_4_atlas_campaign import DIRECTORY, PACKS, build_port_campaign

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT/'mods/hoenn/gen1-4-chamada-portos'
PROOF = ROOT/'Aqui/ia6-kanto/chamada-portos'
MODULE = run_path(str(PACK/'montar.py'))


class PortCalls(unittest.TestCase):
    def test_historical_243_arrival_requires_call(self):
        manifest = json.loads((PACK/'manifest.json').read_bytes())
        pointer, header = MODULE['pointer'], MODULE['map_header']
        begin, hook = MODULE['START'], MODULE['HOOK']
        for ed, row in manifest.items():
            # O #316 é o último par com o atendente instalado.
            data = rom_at_layer(ROOT, ed, 'gen1-4-divisas-mar')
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

    def test_port_batteries(self):
        # Keep the original ROM identity, even when downloads include newer layers.
        installer = run_path(str(PACKS / 'porygon-prayer/install.py'))
        rows = json.loads((DIRECTORY / 'validation.json').read_bytes())['editions']
        manifest = json.loads((PACK / 'manifest.json').read_bytes())
        with TemporaryDirectory() as tmp:
            for ed in ('Normal', 'Hard'):
                game = build_port_campaign(ed, rows[ed], installer, 32 * 1024 * 1024)
                self.assertEqual(MODULE['sha'](game), manifest[ed]['rom_sha256'])
                name = f'Pokemon-Journey-Gen1-4-{ed}.gba'
                if ROOT / CURRENT == PACK / 'manifest.json':
                    self.assertEqual(game, (ROOT / 'roms' / name).read_bytes())
                (Path(tmp) / name).write_bytes(game)
            subprocess.run([sys.executable, '-BS', PROOF / 'conferir.py', '--roms', tmp],
                           cwd=ROOT, check=True)


if __name__ == '__main__':
    unittest.main()
