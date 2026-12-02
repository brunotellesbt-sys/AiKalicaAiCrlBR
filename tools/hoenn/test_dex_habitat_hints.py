import unittest

from verify_dex_habitat_hints import verify


class Gen4HabitatHintsTest(unittest.TestCase):
    def test_patch_chain_and_native_evidence(self):
        verify()
