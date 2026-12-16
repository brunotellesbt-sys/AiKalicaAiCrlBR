"""Local-only guard for the #257 estuary experiment. Does not start the emulator."""

import ctypes
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
PILOT = HERE / "piloto"
sys.path[:0] = [str(PILOT), str(HERE)]
from foz import edited, local_path


class LocalScope(unittest.TestCase):
    def test_stop_before_a_step_past_the_edit(self):
        self.assertTrue(edited((0, 30, 0, 0)))
        for point in (
            (0, 30, 0, 1),
            (0, 29, 1, 16),
            (0, 29, 0, 19),
            (96, 7, -1, 39),
            (96, 7, 40, 0),
            (96, 6, 0, 0),
        ):
            self.assertFalse(edited(point))

        class Outside:
            def adjacent(self, start, key):
                return (0, 30, 0, 1)

            def step(self, *args):
                raise AssertionError("already issued")

        with self.assertRaisesRegex(ValueError, "outside the estuary"):
            local_path(Outside())

    def test_saved_window_changes_once_and_only_for_the_two_faces(self):
        with TemporaryDirectory() as folder:
            lib = Path(folder) / "test.so"
            subprocess.run(
                [
                    "cc",
                    "-shared",
                    "-fPIC",
                    "-std=c99",
                    "-Wall",
                    "-Werror",
                    str(PILOT / "continuar.c"),
                    "-o",
                    str(lib),
                ],
                check=True,
            )
            fn = ctypes.CDLL(str(lib)).refresh
            fn.argtypes = [ctypes.POINTER(ctypes.c_uint16)] * 2
            fn.restype = None
            terrain = (ctypes.c_uint16 * 1600)(*(0x1000 + i for i in range(1600)))
            for map_id, x0, y0 in [
                (0x1D00, 0, 16),
                (0x1D00, 0, 18),
                (0x1D00, 6, 46),
                (0x1E00, 0, 0),
                (0x1E00, 6, 6),
                (0x0760, 0, 0),
            ]:
                for sentinel in (0x3FF, 0x15F9, 0x1145, 0x1170, 0x1123, 0x7123):
                    header = [x0, y0, map_id] + [0xABCD] * 23
                    before = header + [sentinel] * 210 + [0xFEFE] * 16
                    buf = (ctypes.c_uint16 * len(before))(*before)
                    expected = before[:]
                    for i in range(210):
                        x = x0 - 7 + i % 15
                        y = y0 - 7 + i // 15
                        if map_id == 0x1D00:
                            if x == 0 and y in (17, 18) and sentinel == 0x15F9:
                                expected[26 + i] = 0x1170
                            if -40 <= x < 0 and 0 <= y < 40 and sentinel == 0x3FF:
                                expected[26 + i] = terrain[y * 40 + x + 40]
                        if map_id == 0x1E00:
                            if (x, y, sentinel) == (0, 0, 0x1145):
                                expected[26 + i] = 0x1123
                            if 0 <= x < 40 and -40 <= y < 0 and sentinel == 0x3FF:
                                expected[26 + i] = terrain[(40 + y) * 40 + x]
                    for _ in range(2):
                        fn(buf, terrain)
                        self.assertEqual(list(buf), expected)
