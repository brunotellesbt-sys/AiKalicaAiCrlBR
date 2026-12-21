"""Check the delivered gym grids, not only the patch checksum or map dimensions."""

import itertools
import json
import struct
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mods/hoenn/gen1-4-plantas"))
from montar_plantas import EDITIONS, MATERIALS, SPECS, pointer, room, unpack
from plantas import check, layout, leader, steps
from gen1_4_downloads import rom_at_layer

# Última edição com as plantas do #235, antes de substituir os bancos da sala.
LAYER = "gen1-4-circuit-inicio"


def signature(path):
    """Ignore segment length and reflection. Reject a rescaled/mirrored path."""
    turns = []
    for (x, y), (a, b) in itertools.pairwise(path):
        assert (x == a) != (y == b)
        turns.append("R" if a > x else "L" if a < x else "U" if b < y else "D")
    s = "".join(k for k, _ in itertools.groupby(turns))
    return min(s, s.translate(str.maketrans("LR", "RL")))


def distinct(paths):
    # The old Oak and Candice mirrored each other. Karen also started with
    # all of Whitney's turns. Stretching, reflecting or appending fails here.
    codes = [signature(path) for path in paths]
    return not any(b.startswith(a) for a, b in itertools.permutations(codes, 2))


def check_garden(data, i):
    _, _, bank = room(data, i)
    raw = unpack(data, pointer(data, bank + 4))
    meta = pointer(data, bank + 12)

    def words(t):
        return struct.unpack_from("<8H", data, meta + 16 * t)

    def pixels(tile):
        off = (tile & 511) * 32
        return [v >> k & 15 for v in raw[off : off + 32] for k in [0, 4]]

    base, flower = (6, 10) if i == 1 else (4, 9)
    floor = words(MATERIALS[i][2])[:4]
    for t in (*range(base, base + 4), flower):
        if words(t)[:4] != floor:
            raise ValueError("foreign floor")
    for t in (base, base + 1):
        for word in words(t)[4:6]:
            top = pixels(word)
            if any(top[:24]) or not any(top[24:]):
                raise ValueError("cut or missing crown")
        for word in words(t + 2)[6:]:
            if 4 in pixels(word):
                raise ValueError("turquoise roots")


def check_room(data, i):
    _, w, h, path, _ = SPECS[i]
    off, actors, bank = room(data, i)
    attrs = pointer(data, bank + 16)
    cells, trail, props, students = layout(i)
    grid = struct.unpack_from(f"<{w * h}H", data, off)
    walkable = set()
    for j, t in enumerate(grid):
        p = j % w, j // w
        if not t & 0xC00:
            assert t >> 12 == 3
            walkable.add(p)
            warp = p[1] == h - 1
            assert data[attrs + 2 * (t & 511)] == (0x65 if warp else 0)
            if not warp:
                assert t == 0x3200 + MATERIALS[i][3 if p in trail else 2]
        if p in props:
            assert t == 0x3600 + props[p], ("incomplete decoration", i, p)
    assert walkable == cells - set(props)
    assert set(steps(path)) <= trail
    coords = [struct.unpack_from("<hh", data, actors + 24 * j + 4) for j in range(6)]
    assert coords[:2] == [leader(i), (w // 2 + 4, h - 3)]
    actual = []
    for j in range(2, 6):
        ev = actors + 24 * j
        assert data[ev] == j + 1 and data[ev + 12] == 1 and data[ev + 14] == 6
        actual.append((*coords[j], data[ev + 9]))
    assert actual == students
    check(i, walkable, actual)
    if i in (1, 3):
        check_garden(data, i)
    if i == 6:
        meta = pointer(data, bank + 12)
        top = struct.unpack_from("<8H", data, meta + 16 * 6)
        base = struct.unpack_from("<8H", data, meta + 16 * 8)
        assert top[:4] == base[:4] == struct.unpack_from("<4H", data, meta + 16 * 4)
        assert tuple(v ^ 0x800 for v in top[6:] + top[4:6]) == base[4:]


class GymInteriors(unittest.TestCase):
    def test_delivered_layouts(self):
        for ed in EDITIONS:
            data = rom_at_layer(ROOT, ed, LAYER)
            for i in range(8):
                with self.subTest(ed=ed, room=i):
                    check_room(data, i)

    def test_distinct_turns(self):
        self.assertTrue(distinct([r[3] for r in SPECS]))
        reflected = [(7, 18), (7, 12), (3, 12), (3, 8), (1, 8), (1, 6)]
        self.assertFalse(distinct([SPECS[3][3], reflected]))
        self.assertFalse(distinct([SPECS[3][3], reflected + [(6, 6), (6, 2)]]))
        self.assertEqual(
            signature(SPECS[3][3]),
            signature([(7, 18), (7, 12), (3, 12), (3, 8), (1, 8), (1, 6)]),
        )

    def test_emulator_records(self):
        proof = ROOT / "Aqui/provas-gen1-4/ia4/plantas-235"
        builds = json.loads(
            (ROOT / "mods/hoenn/gen1-4-plantas/manifest.json").read_bytes()
        )
        with ZipFile(proof / "provas.zip") as archive:
            self.assertIsNone(archive.testzip())
            for ed in EDITIONS:
                sha = builds[ed]["rom_sha256"]
                battery = sha256(archive.read(f"{ed}/circuito.sav")).hexdigest()
                paths = []
                for i, (_, width, height, path, gates) in enumerate(SPECS):
                    root = f"{ed}/percurso/{i}"
                    run = json.loads(archive.read(f"{root}-route.json"))
                    test = json.loads(archive.read(f"{root}-sight.json"))
                    self.assertEqual(
                        (run["rom_sha256"], test["rom_sha256"]), (sha, sha)
                    )
                    self.assertEqual(
                        (run["battery"], test["battery"]), (battery, battery)
                    )
                    self.assertEqual(run["room"], [87, i])
                    self.assertTrue(run["reward_after_outside_continue"])
                    self.assertEqual(run["leader"], 1760 + i)
                    self.assertEqual([tuple(t) for t in run["path"]], path)
                    self.assertEqual(run["steps"], run["back"] + 1)
                    self.assertEqual(
                        [tuple(t["trigger"]) for t in run["students"]],
                        [g[:2] for g in gates],
                    )
                    self.assertEqual([t["distance"] for t in test["sight"]], [6] * 4)
                    paths.append(run["path"])
                    legacy = json.loads(archive.read(f"{ed}/legado/{i}.json"))
                    self.assertEqual(legacy["old_sha256"], builds[ed]["parent_sha256"])
                    self.assertEqual(legacy["sha256"], sha)
                    self.assertEqual(legacy["landing"], [width // 2, height - 3])
                    self.assertNotEqual(legacy["next"], legacy["landing"])
                    for folder in ("antes", "depois235"):
                        png = archive.read(f"{ed}/{folder}/{i}-mapa.png")
                        self.assertEqual(
                            struct.unpack_from(">II", png, 16),
                            (16 * width, 16 * height),
                        )
                self.assertTrue(distinct(paths))

    def test_fail_on_case_11(self):
        data = bytearray(rom_at_layer(ROOT, "Normal", LAYER))
        grid, _, bank = room(data, 3)
        meta = pointer(data, bank + 12)
        pos = meta + 16 * 4
        saved = data[pos : pos + 16]
        struct.pack_into("<4H", data, pos, 0xB207, 0xB208, 0xB209, 0xB20A)
        with self.assertRaisesRegex(ValueError, "foreign floor"):
            check_garden(data, 3)
        data[pos : pos + 16] = saved
        struct.pack_into("<HH", data, pos + 8, 0xC20B, 0xC20C)
        with self.assertRaisesRegex(ValueError, "crown"):
            check_garden(data, 3)
        data[pos : pos + 16] = saved
        struct.pack_into("<H", data, grid + 2 * (55 * 52 + 21), 0x3602)
        with self.assertRaisesRegex(AssertionError, "incomplete decoration"):
            check_room(data, 3)

    def test_cannot_skip_a_trainer(self):
        cells, _, props, students = layout(3)
        # Open a bypass BEHIND the first trainer without affecting their sight.
        x, y, _ = students[0]
        bypass = {(x + 1, y + k) for k in (-1, 0, 1)}
        with self.assertRaisesRegex(AssertionError, "bypass"):
            check(3, (cells - set(props)) | bypass, students)


if __name__ == "__main__":
    unittest.main()
