import unittest

from verify_phione_egg import verify


class PhioneEggTest(unittest.TestCase):
    def test_both_gen4_patches_and_native_proofs(self):
        verify()
