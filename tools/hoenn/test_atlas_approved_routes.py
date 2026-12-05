"""Guard against restoring the old parallel lane in the release or its evidence."""
from io import BytesIO
import json
import unittest
from zipfile import ZipFile

from PIL import Image

from verify_atlas_approved_routes import DIRECTORY, REMOVED, MAP, PREVIOUS, check_native, sha


class ApprovedChart(unittest.TestCase):
    def test_only_the_three_selected_branches_change_against_hjk(self):
        with Image.open(PREVIOUS / 'mapa-HJK.png') as old, Image.open(DIRECTORY / MAP) as current:
            self.assertEqual(old.size, current.size)
            changed = {(x, y) for y in range(112) for x in range(224)
                       if old.getpixel((5*x, 5*y)) != current.getpixel((5*x, 5*y))}
            self.assertEqual(changed, REMOVED)
            for point in ((160, 63), (160, 64), (160, 65), (164, 63), (162, 62), (112,59), (187,81), (125,84), (101,60)):
                self.assertEqual(current.getpixel(tuple(5*v for v in point)), (49, 106, 180))

    def test_rehashed_zoom_with_the_old_lane_is_rejected(self):
        self.check_changed_capture('atlas-2x.png', (124, 76), (49, 107, 181))

    def test_surf_mount_over_the_shore_is_rejected_after_rehashing(self):
        self.check_changed_capture('ilha-A.png', (112, 78), (0, 0, 0))

    def check_changed_capture(self, name, position, color):
        manifest = json.loads((DIRECTORY / 'validation.json').read_bytes())
        edition = 'Pokemon-Journey-Gen1-4-Normal'
        row = manifest['editions'][edition + '.gba']
        original_bundle = (DIRECTORY / (edition + '.zip')).read_bytes()
        check_native(original_bundle, row, manifest['builds']['4'], manifest['old_battery_sha256'])
        with ZipFile(BytesIO(original_bundle)) as bundle:
            files = {p: bundle.read(p) for p in bundle.namelist()}
        result = json.loads(files['navigation.json'])
        with Image.open(BytesIO(files[name])) as original:
            modified = original.copy()
        modified.putpixel(position, color)
        png = BytesIO()
        modified.save(png, format='PNG')
        files[name] = png.getvalue()
        result['captures'][name] = sha(png.getvalue())
        files['navigation.json'] = json.dumps(result).encode()
        output = BytesIO()
        with ZipFile(output, 'w') as bundle:
            for path, raw in files.items():
                bundle.writestr(path, raw)
        with self.assertRaises(AssertionError):
            check_native(output.getvalue(), row, manifest['builds']['4'], manifest['old_battery_sha256'])
