"""Exercise current downloads and reject regressions even if hashes were refreshed."""
from pathlib import Path
from struct import pack, pack_into
from unittest import TestCase

from gen1_4_stability import (
    EXTRA_BANK, NORMAL_BANK, RECORD_SIZE, check_atlas, check_battles, verify_pair,
)

ROMS = Path(__file__).resolve().parents[2] / "roms"


class Gen14Stability(TestCase):
    def test_live_pair(self):
        verify_pair(ROMS)

    def test_trainer_regressions(self):
        data = bytearray((ROMS / "Pokemon-Journey-Gen1-4-Normal.gba").read_bytes())
        # Entradas anteriores ao #351 e endereço de texto observado com Rodney.
        for offset, old, error in (
            (0x233A3C, bytes.fromhex("f0b54e46"), "ShouldDoTrainerSlide"),
            (0x2339C0, bytes.fromhex("cb00591a164b10b5"), "SetTrainerSlideMessage"),
            (0x233A30, bytes.fromhex("00100000"), "gBattleStruct"),
            (NORMAL_BANK + 165 * RECORD_SIZE + 8, bytes(4), "treinador 165"),
            (EXTRA_BANK + 8, pack("<I", 0x0922C000), "sobrepõe dados de mapas"),
            (EXTRA_BANK + 69 * RECORD_SIZE + 34, bytes(12), "treinador 1972"),
        ):
            with self.subTest(offset=hex(offset)):
                section = slice(offset, offset + len(old))
                original = data[section]
                data[section] = old
                with self.assertRaisesRegex(ValueError, error):
                    check_battles(data)
                data[section] = original

    def test_zoom_overlapping_state_or_returning_to_heap(self):
        data = bytearray((ROMS / "Pokemon-Journey-Gen1-4-Hard.gba").read_bytes())
        pack_into("<I", data, 0x4E6FC8, 0x0203BF00)
        with self.assertRaisesRegex(ValueError, "buffers"):
            check_atlas(data)
        pack_into("<I", data, 0x4E6FC8, 0x0203C800)
        pack_into("<I", data, 0x17AD4C, 0)
        with self.assertRaisesRegex(ValueError, "Zoom"):
            check_atlas(data)
