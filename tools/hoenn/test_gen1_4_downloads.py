"""Exercise the two release identities without changing tracked downloads."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from gen1_4_downloads import CURRENT, verify_downloads
from verify_atlas_route_pruning import atlas_input


class DownloadTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.roms = self.root / 'roms'
        self.roms.mkdir()
        versions = self.root / 'mods/hoenn/versions'
        versions.mkdir(parents=True)
        (self.root / CURRENT).parent.mkdir(parents=True)
        self.variants = []
        manifest, old, live, guide = {}, [], [], []
        for gen in (4, 9):
            for edition in ('Normal', 'Hard'):
                name = f'Pokemon-Journey-Gen1-{gen}-{edition}.gba'
                base = hashlib.sha256(name.encode()).hexdigest()
                self.variants.append(dict(file=name, sha256=base))
                old.append(f'{base}  {name}\n')
                data = (name + ('-updated' if gen == 4 else '')).encode()
                (self.roms / name).write_bytes(data)
                sha = hashlib.sha256(data).hexdigest()
                if gen == 4:
                    manifest[edition] = dict(rom_sha256=sha)
                    guide.append(f'{name} {sha[:8]}\n')
                live.append(f'{sha}  {name}\n')
        (self.root / CURRENT).write_text(json.dumps(manifest))
        (versions / 'SHA256SUMS').write_text(''.join(old))
        (self.roms / 'SHA256SUMS').write_text(''.join(live))
        (self.roms / 'README.md').write_text(''.join(guide))
        verify_downloads(self.root, self.variants)

    def test_atlas_uses_the_sealed_pair_and_preserves_other_paths(self):
        for row in self.variants:
            name = row['file']
            original = 'roms/' + name
            expected = 'mods/hoenn/versions/' + name if 'Gen1-4-' in name else original
            self.assertEqual(atlas_input(dict(edition=name, base=original), self.root),
                             self.root / expected)
        test = 'Pokemon-Journey-TESTE.gba'
        review = 'roms/rom-de-teste/' + test
        self.assertEqual(atlas_input(dict(edition=test, base=review), self.root), self.root / review)
        with self.assertRaises(ValueError):
            atlas_input(dict(edition=test, base='roms/' + test), self.root)
        with self.assertRaises(ValueError):
            atlas_input(dict(edition='../other.gba', base='roms/../other.gba'), self.root)

    def test_reject_stale_rom_even_if_checksums_are_rewritten(self):
        name = 'Pokemon-Journey-Gen1-4-Hard.gba'
        (self.roms / name).write_bytes(name.encode())
        sums = self.roms / 'SHA256SUMS'
        sums.write_text(''.join(f"{hashlib.sha256((self.roms/r['file']).read_bytes()).hexdigest()}  {r['file']}\n"
                                for r in self.variants))
        with self.assertRaisesRegex(ValueError, 'Hard.gba'):
            verify_downloads(self.root, self.variants)

    def test_reject_stale_guide(self):
        (self.roms / 'README.md').write_text('anterior')
        with self.assertRaisesRegex(ValueError, 'README.md'):
            verify_downloads(self.root, self.variants)

    def test_reject_missing_sums(self):
        (self.roms / 'SHA256SUMS').write_text('')
        with self.assertRaisesRegex(ValueError, 'SHA256SUMS'):
            verify_downloads(self.root, self.variants)


if __name__ == '__main__':
    unittest.main()
