"""Integration checks against the frozen source of revision 171."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from atlas_surf_dives import patch_specs, reserve_patches, stage
from atlas_surf_runtime import stage as stage_runtime
from atlas_surf_source import Source
from test_atlas_surf_dives import fixture_plan


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / '.local/generated-area-review-src'


@unittest.skipUnless((SOURCE / '.journey-generated-area-review').is_file(), 'Frozen source171 not installed')
class SourceIntegrationTests(unittest.TestCase):
    def prepare(self):
        from candidate_layer import Layer
        from prepare_generated_area_review import PRIOR, LAYER
        from atlas_surf_layer import stage_geometry
        layer = Layer(SOURCE, 'atlas-dive-staging-test', PRIOR+[LAYER])
        plan = reserve_patches(fixture_plan())
        for chunk in plan['chunks']:
            chunk.pop('group_index')
        # Native coordinates, not universal metatile IDs. The two samples are
        # authenticated afresh against the immutable layer171 source below.
        terrain = Source(SOURCE)
        words = terrain.words('Route127'); layout = terrain.layout('Route127')
        wet = next((i % layout['width'], i // layout['width']) for i, w in enumerate(words)
                   if w >> 12 == 1 and not w & 0xC00 and terrain.water('Route127', i % layout['width'], i // layout['width']))
        reef = next((i % layout['width'], i // layout['width']) for i, w in enumerate(words) if w & 0xC00)
        donors = {c['name']: dict(map='Route127', water_tile=list(wet), reef_tile=list(reef)) for c in plan['chunks']}
        bound, _ = stage_geometry(layer, plan, donors)
        stage_runtime(layer, bound)
        return layer, bound

    def test_real171_staging_preserves_underwater_geometry_portals_actors_and_native_effects(self):
        layer, plan = self.prepare()
        originals = {s['depth']: (SOURCE / f'data/maps/{s["depth"]}/map.json').read_bytes() for s in patch_specs()}
        report = stage(layer, plan, donor=dict(map='Route127', tile=[72, 49]))
        self.assertEqual(report['patch_cells'], 75)
        self.assertEqual(report['deep_water_word'], 0x114F)
        self.assertEqual(report['donor']['behavior'], 0x12)
        for spec in patch_specs():
            name = spec['depth']; original = json.loads(originals[name])
            actual = json.loads(layer.outputs[f'data/maps/{name}/map.json'])
            expected = deepcopy(original)
            expected['connections'] = [r for r in expected['connections'] if r['direction'] != 'emerge']
            self.assertEqual(actual, expected)
            self.assertEqual((SOURCE / f'data/maps/{name}/map.json').read_bytes(), originals[name])
            source_layouts = json.loads((SOURCE / 'data/layouts/layouts.json').read_text())['layouts']
            layout = next(r for r in source_layouts if r['id'] == actual['layout'])
            self.assertNotIn(layout['blockdata_filepath'], layer.outputs)
            self.assertNotIn(f'data/maps/{spec["sanctuary"]}/map.json', layer.outputs)
        self.assertNotIn('src/field_control_avatar.c', layer.outputs)
        self.assertNotIn('src/field_screen_effect.c', layer.outputs)
        overworld = layer.outputs['src/overworld.c'].decode()
        self.assertNotIn('GetAttributeByMetatileIdAndMapLayout(', overworld)
        self.assertLess(overworld.index('s8 atlas = JourneyAtlasSetDiveWarp'), overworld.index('    connection = GetMapConnection(dir);'))
        self.assertIn('SetWarpDestinationToDiveWarp();', overworld)
        self.assertTrue(report['signed_warp_abi_checked'])
        self.assertFalse(report['native_validated'])

    def test_frlg_donor_or_unreserved_bank_is_rejected_instead_of_copying_a_magic_id(self):
        layer, plan = self.prepare()
        with self.assertRaisesRegex(ValueError, 'Emerald bank'):
            stage(layer, plan, donor=dict(map='OneIsland_Frlg', tile=[0, 0]))
        layouts = json.loads(layer.outputs['data/layouts/layouts.json'])
        first = json.loads(layer.outputs[f'data/maps/{plan["chunks"][0]["name"]}/map.json'])
        layout = next(r for r in layouts['layouts'] if r['id'] == first['layout'])
        layout['secondary_tileset'] = 'gTileset_Fallarbor'
        layer.stage('data/layouts/layouts.json', json.dumps(layouts))
        with self.assertRaisesRegex(ValueError, 'donor graphics banks'):
            stage(layer, plan, donor=dict(map='Route127', tile=[72, 49]))
