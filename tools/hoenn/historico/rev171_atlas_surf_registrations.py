"""Integration checks against the frozen source of revision 171."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import unittest
from atlas_surf_adapters import plan_adapters
from atlas_surf_geometry import chunk_water, plan_geometry
from atlas_surf_plan import plan_reserved_geometry
from atlas_surf_registrations import propose_registrations
from atlas_surf_source import Source
from atlas_surf_truth import decode_atlas


@unittest.skipUnless(shutil.which('cc') or shutil.which('gcc'),'Native behavior enum compiler required')
class Actual171RegistrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo = Path(__file__).resolve().parents[3]
        cls.path = cls.repo/'.local/generated-area-review-src'
        if not (cls.path/'src/data/journey_world_map.h').is_file():
            raise unittest.SkipTest('Immutable source171 is not available locally')
        from restore_generated_area_review import verify_prefix
        cls.before = verify_prefix(cls.path,complete=True)
        cls.source = Source(cls.path)
        cls.truth = decode_atlas(cls.source.read('src/data/journey_world_map.h').decode())
        cls.inventory = json.loads((cls.repo/'docs/design/atlas-surf-layout/parent-inventory.json').read_bytes())['adapters']
        cls.result = propose_registrations(cls.source,cls.inventory,cls.truth)

    def test_every_inventory_component_has_one_valid_concrete_registration(self):
        result = self.result
        self.assertEqual(result['conflicts'],[])
        self.assertEqual({(r['native_map'],r['component']) for r in result['registrations']},
                         {(r['native_map'],r['component']) for r in self.inventory['adapters']})
        self.assertTrue(result['all_inventory_components_registered'])
        rechecked = plan_adapters(self.source,self.inventory,
            plan_geometry(self.truth.blue_pixels-{(96,40)}),result['registrations'],self.truth)
        self.assertTrue(rechecked['complete_component_coverage'])

    def test_all_reservations_partition_the_same_real_route_water(self):
        pixels = self.truth.blue_pixels-{(96,40)}
        plan = plan_reserved_geometry(pixels,self.result['adapter_plan']['reservations'])
        cells = set()
        for chunk in plan['chunks']:
            for x,y in chunk_water(chunk):
                point = chunk['origin'][0]+x,chunk['origin'][1]+y
                self.assertNotIn(point,cells)
                cells.add(point)
        original = plan_geometry(pixels)
        self.assertEqual(len(cells),original['water_tiles'])
        self.assertEqual(cells,{(c['origin'][0]+x,c['origin'][1]+y) for c in original['chunks'] for x,y in chunk_water(c)})
        self.assertTrue(all(r['ecology_owner']==r['evidence']['native_map']
                            for r in self.result['adapter_plan']['reservations']))

    def test_ever_grande_native_height3_and_narrow_mouths_are_explicit(self):
        upper = next(b for b in self.result['adapter_plan']['bindings']
                     if (b['native_map'],b['component'])==('EverGrandeCity',2))
        self.assertEqual(upper['native_heights'],[3])
        self.assertTrue(upper['transition_height_zero_only_in_new_adapter'])
        narrow = {r['native_map']:r['mouth_width'] for r in self.result['registrations'] if r['mouth_width']<6}
        self.assertEqual(narrow,{'JourneyRoute12Shipyard':4,'Route12_Frlg':4,'Route14_Frlg':2,'NavelRock_Harbor_Frlg':5})
        stub = next(r for r in self.result['fitting_summary'] if (r['native_map'],r['component'])==('JourneyRoute12Shipyard',0))
        self.assertEqual(stub['atlas_ink_component_pixels'],2)
        self.assertIn('Global SCC including small real ink stubs and native land/Surf transitions.',self.result['pending'])

    def test_full_parent_contract_and_art_are_still_exact(self):
        from restore_generated_area_review import verify_prefix
        self.assertEqual(self.before,verify_prefix(self.path,complete=True))
        self.assertEqual(dict(self.truth.array_sha256),dict(decode_atlas(
            (self.path/'src/data/journey_world_map.h').read_text()).array_sha256))

    def test_new_route127_corner_requires_opt_in_and_keeps_actual_native_words(self):
        selected=deepcopy(self.inventory)
        selected['adapters']=[r for r in selected['adapters'] if r['native_map']=='Route127']
        result=propose_registrations(self.source,selected,self.truth,allow_extended_native_contacts=True)
        contacts=result['adapter_plan']['bindings'][0]['source_wet_mouth']
        extended=[w for w in contacts if w.get('newly_authored_corner_contact')]
        self.assertTrue(extended)
        self.assertTrue(any(not w['old_neighbor_passable'] for w in extended))
        labels,_=self.source.water_components('Route127')
        for w in extended:
            self.assertEqual(labels[tuple(w['native_tile'])],selected['adapters'][0]['component'])
            self.assertEqual(w['words'][1],self.source.word('Route127',*w['native_tile']))
            self.assertEqual(w['native_blockdata_sha256'],hashlib.sha256(self.source.read(
                self.source.layout('Route127')['blockdata_filepath'])).hexdigest())
            self.assertEqual(w['words'][0],self.source.word(w['retired_map'],*w['retired_tile']))
            self.assertTrue(w['native_word_preserved'])
        self.source.assert_unchanged()
