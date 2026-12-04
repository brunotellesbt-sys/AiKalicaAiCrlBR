"""Only the recorded avatar and its sector checksum may change in a recovered battery."""
import unittest

from recover_ia6_avatar_saves import CAMPAIGN, MILESTONES, ROOT, SECTOR, recover, sections


class RecoveredAvatarSaves(unittest.TestCase):
    def test_both_flash_slots_preserve_campaign_data(self):
        batteries = dict(recover())
        self.assertEqual(set(batteries), set(MILESTONES))
        for name, restored in batteries.items():
            with self.subTest(save=name):
                original = (CAMPAIGN / 'saves' / name).read_bytes()
                self.assertEqual(restored, (ROOT / 'Aqui/ia5-protagonista/saves' / name).read_bytes())
                self.assertEqual(len(original), len(restored))
                expected = set()
                for slot in range(2):
                    start = sections(original, slot)[3]
                    # ARM SaveBlock1.vars[0x5f] is at byte 854 of sector 3.
                    if original[start + 854] == 3:
                        expected.update((start + 854, start + SECTOR - 10))
                    self.assertEqual(restored[start + 854:start + 856], b'\x01\x00')
                differences = {i for i, (a, b) in enumerate(zip(original, restored)) if a != b}
                self.assertEqual(differences, expected)
                self.assertEqual(len(differences), 2 if name == 'normal-navio-19-recrutas.sav' else 4)


if __name__ == '__main__':
    unittest.main()
