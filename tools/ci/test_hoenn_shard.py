"""Check partition coverage and failure propagation without a ROM checkout."""
import io
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from hoenn_shard import select


class Shards(unittest.TestCase):
    def test_each_module_once_with_all_its_tests(self):
        cases = [unittest.TestSuite(unittest.FunctionTestCase(lambda: None)
                                   for _ in range(size)) for size in range(1, 9)]
        full = unittest.TestSuite(cases)
        for total in (1, 2, 3, 5):
            parts = [select(full, i, total) for i in range(total)]
            self.assertCountEqual([id(mod) for part in parts for mod in part], list(map(id, cases)))
            self.assertEqual(sum(p.countTestCases() for p in parts), full.countTestCases())

    def test_reject_invalid_and_empty(self):
        suite = unittest.TestSuite([unittest.FunctionTestCase(lambda: None)])
        for index, total in ((-1, 3), (3, 3), (0, 0), (1, 2)):
            with self.assertRaises(ValueError):
                select(suite, index, total)

    def test_failed_import_still_fails_a_shard(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "test_bad_import_385.py").write_text("raise ImportError('fixture')\n")
            loader = unittest.TestLoader()
            suite = loader.discover(tmp)
            self.addCleanup(sys.path.remove, tmp)
            result = unittest.TextTestRunner(stream=io.StringIO()).run(select(suite, 0, 1))
            self.assertFalse(result.wasSuccessful())
            self.assertEqual(len(result.errors), 1)
