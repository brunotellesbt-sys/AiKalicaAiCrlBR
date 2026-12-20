"""Integration checks against the frozen source of revision 170."""
import hashlib
from pathlib import Path
import unittest
import generated_coast_cameras as cameras
from marine_corner_coherence import Source


ROOT = Path(__file__).resolve().parents[3]
PARENT = ROOT/'.local/coast-scenery-review-src'


@unittest.skipUnless((PARENT/'.journey-coast-scenery-review').is_file(),'Frozen layer 170 source unavailable')
class FrozenCameraSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = Source(PARENT)

    def test_two_pops_and_three_controls_have_explicit_source_owners(self):
        for case in cameras.REPRO_CASES+cameras.CONTROL_CASES:
            with self.subTest(case=case['label']):
                self.assertEqual(cameras.legacy_metatile(self.inputs,case['map'],*case['cell']),0x243)
                view = cameras.source_apron_view(self.inputs,case['map'],*case['cell'])
                self.assertTrue(view['accepted'])
                self.assertEqual(view['metatile'],case['expected_metatile'])
                self.assertTrue(view['owners'])

    def test_real_fill21_tie_remains_rejected_without_changing_terrain(self):
        view = cameras.source_apron_view(self.inputs,'JourneyWorldFill21Right',-1,41)
        self.assertFalse(view['accepted'])
        self.assertIsNone(view['metatile'])
        self.assertEqual({row['owner']['distance'] for row in view['owners']},{7})
        self.assertEqual({row['metatile'] for row in view['owners']},{0x12B,0x243})

    def test_apron_repair_changes_only_drawing_runtime_and_keeps_eleven_east_openings(self):
        before = (PARENT/cameras.PATH).read_bytes()
        class Capture:
            source = PARENT
            expected = {cameras.PATH:hashlib.sha256(before).hexdigest()}
            outputs = {}
            def stage(self,path,content):
                self.outputs[path] = content.encode() if isinstance(content,str) else content
        layer = Capture()
        cameras.repair(layer)
        self.assertEqual(set(layer.outputs),{cameras.PATH})
        after = layer.outputs[cameras.PATH].decode()
        self.assertEqual(after.replace(cameras.C_HELPERS+'\n','').replace(cameras.GATE,''),before.decode())
        openings = cameras.seven_east_openings(self.inputs)
        expected = [dict(map=cameras.OPENING_MAP,player=[16,y],direction='right',
                         neighbor=cameras.OPENING_NEIGHBOR,target=[0,y],blocks=[0x112B,0x112B]) for y in range(1,12)]
        self.assertEqual(openings,expected)
