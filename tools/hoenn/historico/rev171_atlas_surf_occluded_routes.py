"""Integration checks against the frozen source of revision 171."""
import unittest
from atlas_surf_occluded_routes import HEADER, MARKER, extract_occluded_routes
from test_atlas_surf_occluded_routes import EXPECTED, SOURCE, MemorySource, portable_fixture


class OccludedRoutesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, _, _, cls.proof = portable_fixture()

    def test_actual_restored_source_matches_portable_historical_fixture(self):
        if not (SOURCE/HEADER).exists():
            self.skipTest('Optional full source171 reconstruction is not installed')
        original = {p: (SOURCE/p).read_bytes() for p in (HEADER, MARKER)}
        pixels, proof = extract_occluded_routes(MemorySource(original))
        self.assertEqual(pixels, EXPECTED)
        self.assertEqual(proof['branches'], self.proof['branches'])
        self.assertEqual({p: (SOURCE/p).read_bytes() for p in original}, original)
