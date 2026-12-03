import unittest

from verify_frontier_dex_habitats import verify


class CombinedGen4Evidence(unittest.TestCase):
    def test_frontier_and_dex_on_same_two_roms(self):
        verify()
