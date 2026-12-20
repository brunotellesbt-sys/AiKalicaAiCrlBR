"""Regressions for unused native maps and the isolated host-C oracle."""
from types import SimpleNamespace
import unittest

from atlas_surf_regional_projection import NativeProjection


class MapIdentityTests(unittest.TestCase):
    def test_unused_map_and_constant_fail_explicitly(self):
        projection = NativeProjection.__new__(NativeProjection)
        projection.inputs = SimpleNamespace(
            maps={'Unused': {'id': 'MAP_UNUSED'}}, identities={},
            by_id={'MAP_UNUSED': 'Unused'})
        for name in ('Unused', 'MAP_UNUSED'):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'no compiled identity'):
                projection._map_name(name)


if __name__ == '__main__':
    unittest.main()
