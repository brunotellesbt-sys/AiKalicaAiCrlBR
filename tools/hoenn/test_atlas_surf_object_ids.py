"""Numeric object/clone IDs and backend staging on portable fixtures."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from atlas_surf_object_ids import (BACKEND_PATH, native_local_id, render_backend,
                                    stage_object_id_backend, validate_object_ids)


def backend_fixture():
    """Small textual shape fixture for backend staging."""
    return '''string get_generated_warning(const string &filename, bool isAsm) {
}
string generate_map_events_text(Json map_data) {
    text << "\\tobject_event " << i + 1 << ", "
    text << "\\tclone_event " << i + 1 << ", "
}
void process_event_constants() {
        auto obj_events = map_data["object_events"].array_items();
                map_ids_text << "#define " << json_to_string(obj_event, "local_id") << " " << i + 1 << "\\n";
}
'''


class NumericIdTests(unittest.TestCase):
    def test_numeric_field_differs_from_native_macro_name(self):
        self.assertEqual(native_local_id(dict(local_id='SOME_MACRO'),6),7)
        self.assertEqual(native_local_id(dict(local_id='SOME_MACRO',native_local_id=240),0),240)
        self.assertEqual(native_local_id(dict(native_local_id=2.0),0),2)
        self.assertEqual(validate_object_ids([{} for _ in range(255)]),list(range(1,256)))
        self.assertEqual(validate_object_ids([dict(native_local_id=255),dict(native_local_id=1)]),[255,1])

    def test_invalid_or_duplicate_effective_ids_fail_closed(self):
        for value in (None,True,False,0,256,-1,2.5,'2','SYMBOL',{},[]):
            with self.subTest(value=value),self.assertRaises(ValueError):
                native_local_id(dict(native_local_id=value),0)
        for events in ([dict(native_local_id=2),{}],
                       [dict(native_local_id=1),dict(native_local_id=1)],
                       [{} for _ in range(256)]):
            with self.subTest(events=len(events)),self.assertRaises(ValueError):
                validate_object_ids(events)

    def test_strict_backend_patch_is_idempotent_and_stage_only(self):
        original = backend_fixture();patched = render_backend(original)
        self.assertEqual(render_backend(patched),patched)
        self.assertIn('object_event " << local_ids[i]',patched)
        self.assertIn('clone_event " << local_ids[i]',patched)
        self.assertIn('json_to_string(obj_event, "local_id") << " " << local_ids[i]',patched)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            target = path/BACKEND_PATH;target.parent.mkdir(parents=True);target.write_text(original)
            class Layer:
                source = path
                outputs = {}
                expected = {BACKEND_PATH:hashlib.sha256(original.encode()).hexdigest()}
                def stage(self,name,raw): self.outputs[name] = raw
            layer = Layer()
            first = stage_object_id_backend(layer);second = stage_object_id_backend(layer)
            self.assertFalse(first['already_installed'])
            self.assertTrue(second['already_installed'])
            self.assertEqual(target.read_text(),original)
            self.assertEqual(layer.outputs[BACKEND_PATH].decode(),patched)
        for bad in (original.replace('clone_event','changed_event'),
                    patched.replace('local_ids[i]','i + 1',1)):
            with self.assertRaises(ValueError): render_backend(bad)


if __name__ == '__main__': unittest.main()
