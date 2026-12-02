import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from verify_phione_frontier import DIRECTORY, EDITIONS, verify_native
from package_versions import ROOT, package


class IntegratedEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((DIRECTORY / 'validation.json').read_bytes())

    def verify(self, bundle, edition):
        verify_native(bundle, edition, self.manifest['editions'][edition]['rom_sha256'],
                      self.manifest['elf_sha256'])

    def test_native_evidence_for_each_compiled_edition(self):
        for edition in EDITIONS:
            with self.subTest(edition=edition):
                self.verify((DIRECTORY / (edition + '.zip')).read_bytes(), edition)

    def test_two_edition_candidate_cannot_replace_the_release_bases(self):
        with TemporaryDirectory() as directory:
            source = Path(directory)
            (source / '.journey-phione-frontier').touch()
            for target in (ROOT / 'roms', ROOT / 'roms/rom-de-teste', ROOT / 'mods/hoenn/versions'):
                with self.subTest(target=target), self.assertRaisesRegex(ValueError, 'stage_pages'):
                    package(source, target)

    def test_regular_service_cannot_substitute_for_the_first_qualifying_trip(self):
        buffer = BytesIO()
        with ZipFile(DIRECTORY / 'Normal.zip') as original, ZipFile(buffer, 'w') as modified:
            for name in original.namelist():
                raw = original.read(name)
                if name == 'trip-18/trip.json':
                    row = json.loads(raw)
                    row['response'] = 'Journey_Ferry_BoardText'
                    raw = json.dumps(row).encode()
                modified.writestr(name, raw)
        with self.assertRaises(AssertionError):
            self.verify(buffer.getvalue(), 'Normal')
