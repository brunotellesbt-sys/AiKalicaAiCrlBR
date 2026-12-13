"""Offline checks for the Gen 1–4 rival move patches."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / 'Aqui/ia6-kanto/golpes-rivais'
PATCH = ROOT / 'mods/hoenn/gen1-4-rivais-golpes'


class RivalMoveTests(unittest.TestCase):
    def test_native_teams_and_duels(self):
        subprocess.run([sys.executable, '-BS', PROOF / 'conferir_golpes.py'], check=True, cwd=ROOT)

    def test_trainer_banks_and_distinct_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'test'
            subprocess.run(['cc', '-std=c99', '-Wall', '-Wextra', '-Werror',
                            '-I', PATCH, PROOF / 'controle.c', '-o', exe], check=True)
            actual = subprocess.check_output([exe], text=True)
            expected = subprocess.check_output([
                sys.executable, '-BS', '-c',
                'from conferir_golpes import budget\n'
                'for i in range(3806):\n'
                '    if budget(i) != 4: print(i, budget(i))',
            ], cwd=PROOF, text=True)
            self.assertEqual(len(expected.splitlines()), 55)
            self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
