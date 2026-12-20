"""Integration checks against the frozen source of revision 171."""
import json
from pathlib import Path
import re
import shutil
import unittest
from atlas_surf_legacy import NAVIGATION_PATH
from atlas_surf_source import Source
from test_atlas_surf_legacy import Probe


@unittest.skipUnless(shutil.which('gcc') or shutil.which('cc'), 'Native host compiler required')
class Revision171LegacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo = Path(__file__).resolve().parents[3]
        cls.source_path = cls.repo / '.local/generated-area-review-src'
        if not (cls.source_path/NAVIGATION_PATH).exists():
            raise unittest.SkipTest('Immutable revision171 source is not available locally')
        # Read and verify the full prepared171 contract, then stage only in
        # memory. Neither the source tree nor any ROM/ELF is modified.
        from candidate_layer import Layer
        from restore_generated_area_review import LAYERS, verify_prefix
        cls.parent = verify_prefix(cls.source_path, complete=True)
        inventory = json.loads((cls.repo/'docs/design/atlas-surf-layout/parent-inventory.json').read_bytes())
        cls.records = inventory['coasts']['retired_maps']
        cls.layer = Layer(cls.source_path,'atlas-legacy-test',LAYERS)
        cls.probe = Probe(Source(cls.source_path),cls.layer,cls.records)

    @classmethod
    def tearDownClass(cls):
        cls.probe.close()

    def test_all_actual_legacy_cells_and_65536_map_identities(self):
        self.assertEqual(self.probe.lib.every_retired_cell(),0)
        self.assertEqual(self.probe.lib.every_16_bit_id(),0)
        self.assertEqual(self.probe.lib.all_clamps_and_invalid_coordinates(),0)

    def test_every_preserved_grid_and_compiled_byte_budget(self):
        self.assertEqual(self.probe.lib.every_retained_grid(),0)
        metadata = self.probe.metadata
        self.assertEqual(self.probe.lib.legacy_bytes(),metadata['legacy_data_bytes'])
        self.assertEqual(self.probe.lib.original_bytes(),metadata['navigation_data_bytes_before'])
        self.assertEqual(self.probe.lib.active_bytes(),metadata['navigation_data_bytes_after'])
        self.assertGreater(metadata['data_bytes_freed'],0)
        # Every byte outside these two array initializers is preserved too,
        # including the older anchors/projections and all declarations.
        def outside_arrays(header):
            for name in ('sWorldNavigationPixels','sWorldTileGrids'):
                header = re.sub(r'(\b'+name+r'\s*\[\s*\]\s*=\s*\{).*?(\};)',
                                r'\1\2',header,flags=re.S)
            return header
        self.assertEqual(outside_arrays(self.probe.original),
                         outside_arrays(self.layer.outputs[NAVIGATION_PATH].decode()))

    def test_parent_contract_is_still_byte_identical(self):
        from restore_generated_area_review import verify_prefix
        self.assertEqual(self.parent,verify_prefix(self.source_path,complete=True))
