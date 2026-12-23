"""Test both estuaries from the common #263 base, without installing the archived one."""

from collections import deque
import ctypes
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import before_estuary
from water_path_saves import ROOT, EDITIONS, PAYLOAD, digest, slots

PROOF = ROOT / "Aqui/provas-gen1-4/ia3/rota114/braco"
PACK = PROOF / "prototipo"
PUBLIC = run_path(str(ROOT / "mods/hoenn/gen1-4-foz/montar.py"))
# O protótipo arquivado tem seu próprio terreno.py. Isolar o nome durante
# a carga para não substituir a versão usada pelas ilhotas e Circuit Town.
with patch.dict(sys.modules), patch.object(sys, "path", sys.path.copy()):
    sys.modules.pop("terreno", None)
    M = run_path(str(PACK / "montar.py"))
GROUPS = run_path(str(ROOT / "Aqui/alerta-visual-234/ia1/grupos.py"))
PINS = {
    "Normal": "7833302502e7ded079830fa313cabaf479ae81533ee330b176bd706dedc65a53",
    "Hard": "a537fb50f9444fa747cd47da67c5c9e7bf0473df4ebbee73faf112d741e02d7d",
}
OUT = "RDD" + "L" * 12 + "D" * 3 + "L" * 4 + "D" * 10
PATH = OUT + OUT[::-1].translate(str.maketrans("LRUD", "RLDU"))
MOUTH = (96, 7)
START = (0, 29, 0, 16)
SEA = (92, 74, 24, 0)


def game(ed):
    rom = M["install"](before_estuary(ROOT, ed), ed)
    if digest(rom) != PINS[ed]:
        raise ValueError("Wrong ROM for the estuary evidence")
    return rom


def gps(c, pos):
    g, m, x, y = pos
    if (g, m) == (92, 74):
        table = c.pointer(0x150060)
        [(_, left, top, w, h)] = [
            r
            for r in (unpack_from("<HhhBB", c.data, table + 8 * i) for i in range(533))
            if r[0] == 0x5C4A
        ]
        if (w, h) != c.layout(g, m)[:2] or not (0 <= x < w and 0 <= y < h):
            raise ValueError(pos)
        return (left + x) // 8, (top + y) // 8
    table = c.pointer(0x17B180)
    [(offset, _, w, h)] = [
        r
        for r in (unpack_from("<IHHHxx", c.data, table + i * 12) for i in range(150))
        if r[1] == g * 256 + m
    ]
    if (w, h) != c.layout(g, m)[:2] or not (0 <= x < w and 0 <= y < h):
        raise ValueError(pos)
    return unpack_from("BB", c.data, c.pointer(0x17B184) + 2 * (offset + y * w + x))


def distances(coast, start, *, sea_only=False):
    """Shortest reciprocal Surf routes to the two archived reference points."""
    targets = ((37, 8, 9, 18), (0, 30, 5, 35))
    dist = {start: 0}
    pending = deque([start])
    while pending and not all(p in dist for p in targets):
        p = pending.popleft()
        if dist[p] >= 512:
            break
        for key, back in zip("UDLR", "DURL"):
            to = coast.adjacent(p, key)
            if not to or to in dist or (sea_only and to[:2] == (96, 8)):
                continue
            if coast.word(to) & 0xFC00 == 0x1000 and coast.adjacent(to, back) == p:
                dist[to] = dist[p] + 1
                pending.append(to)
    return tuple(dist.get(p) for p in targets)


class PublishedEstuary114(unittest.TestCase):
    def test_no_stacking_or_cross_rollback(self):
        for ed in EDITIONS:
            base = before_estuary(ROOT, ed)
            current = PUBLIC["install"](base, ed)
            archived = M["install"](base, ed)
            for recipe, other in [(M, current), (PUBLIC, archived)]:
                with self.assertRaises(ValueError):
                    recipe["install"](other, ed)
                with self.assertRaises(ValueError):
                    recipe["parent"](other, ed)
            self.assertEqual(PUBLIC["parent"](current, ed), M["parent"](archived, ed))
            # A header with the correct ID but the wrong grid must not pass.
            for image in (current, archived):
                c = M["Coast"](image)
                group = c.pointer(0x1516C90 + 96 * 4)
                header = c.pointer(group + 7 * 4)
                damaged = bytearray(image)
                damaged[header : header + 4] = image[
                    c.pointer(group) : c.pointer(group) + 4
                ]
                with self.assertRaises(ValueError):
                    list(GROUPS["map_headers"](damaged))

    def test_both_destinations_via_each_published_outlet(self):
        # No emulator visits. The control runs in #264 stop on the edited reef.
        for ed in EDITIONS:
            base = before_estuary(ROOT, ed)
            c = M["Coast"](PUBLIC["install"](base, ed))
            self.assertEqual(distances(M["Coast"](base), START), (None, None))
            self.assertEqual(distances(c, START), (422, 136))
            for x in range(2, 6):
                port = (92, 69, x, 0)
                self.assertEqual(c.step(port, "U"), (96, 8, x - 1, 30))
                # The other three openings cannot hide a dead end at this one.
                self.assertEqual(distances(c, port, sea_only=True), (297 + x, 17 - x))


class ArchivedEstuary114(unittest.TestCase):
    def test_rebuild_rollback_and_registry(self):
        for ed in EDITIONS:
            rom = game(ed)
            old = M["parent"](rom, ed)
            self.assertEqual(M["install"](old, ed), rom)
            with self.assertRaises(ValueError):
                M["install"](rom, ed)
            with self.assertRaises(ValueError):
                M["parent"](rom[:-1], ed)
            prior, now = [
                {(g, m): p for g, m, p in GROUPS["map_headers"](data)}
                for data in (old, rom)
            ]
            self.assertEqual(now.keys() - prior.keys(), {MOUTH})
            self.assertEqual(len(now), 2049)
            now.pop(MOUTH)
            self.assertEqual(now, prior)
            c = M["Coast"](rom)
            warp = c.pointer(0x4DF400)
            self.assertEqual(rom[warp : warp + 8], old[0x4DF3F0:0x4DF3F8])
            self.assertEqual(c.layout(*MOUTH)[:2], (22, 31))
            self.assertEqual(c.layout(*MOUTH)[3], [(4, 0, 0, 29), (1, -17, 92, 74)])
            owners = c.pointer(0x89F928)
            self.assertEqual(unpack_from("<I", rom, 0x89F92C)[0], 8)
            prev = M["Coast"](old)
            start = prev.pointer(0x89F928)
            self.assertEqual(
                rom[owners : owners + 16], old[start : start + 14] + bytes((30, 0))
            )
            grid = prev.layout(0, 29)[2]
            for off, n in [
                (0x915CB8, 9344),
                (0x9EA918, 2048),
                (0x9048B4, 32),
                (0x9098B4, 50176),
                (prev.pointer(0x150060), 533 * 8),
                (0x22E854, 0x24C),
            ]:
                self.assertEqual(rom[off : off + n], old[off : off + n])
            self.assertEqual(prev.pointer(0x150060), c.pointer(0x150060))
            self.assertEqual(c.layout(0, 29)[2], grid)
            size = 2 * 40 * c.layout(0, 29)[1]
            changed = [
                i // 2
                for i in range(grid, grid + size, 2)
                if old[i : i + 2] != rom[i : i + 2]
            ]
            self.assertEqual(changed, [grid // 2 + 18 * 40])
            self.assertEqual(prev.word((0, 29, 0, 18)), 0x15F9)
            self.assertEqual(c.word((0, 29, 0, 18)), 0x1170)

    def test_all_water_is_connected_and_blue_on_both_scales(self):
        art = Image.open(ROOT / "mods/hoenn/gen1-4-lavender-lunar/mapa.png").convert(
            "RGB"
        )
        for ed in EDITIONS:
            c = M["Coast"](game(ed))
            wet = set()
            rocks = 0
            for x in range(22):
                for y in range(31):
                    p = (*MOUTH, x, y)
                    word = c.word(p)
                    if word == 0x748:
                        self.assertEqual(
                            [
                                c.word((*MOUTH, x + i, y + j))
                                for j in range(2)
                                for i in range(2)
                            ],
                            [0x748, 0x749, 0x750, 0x751],
                        )
                        rocks += 1
                    if word & 0xFC00 == 0x1000:
                        wet.add(p)
                        u, v = gps(c, p)
                        self.assertEqual((u, v), (14 + x // 8, 77))
                        self.assertEqual(art.getpixel((5 * u, 5 * v)), (49, 106, 180))
                        self.assertEqual(c.data[0x9098B4 + 448 * v + u] & 15, 2)
            self.assertEqual((len(wet), rocks), (159, 10))
            self.assertEqual(
                [gps(c, (0, 29, x, 18)) for x in range(3)],
                [(16, 77), (16, 77), (17, 77)],
            )
            start = c.step((0, 29, 0, 18), "L")
            reached = {start}
            todo = deque([start])
            exits = set()
            while todo:
                p = todo.popleft()
                for key in "UDLR":
                    to = c.adjacent(p, key)
                    if not to or c.word(to) & 0xFC00 != 0x1000:
                        continue
                    self.assertEqual(c.step(p, key), to)
                    # Recompute the marker on the far side from its own table.
                    u, v = gps(c, p)
                    a, b = gps(c, to)
                    self.assertIn(
                        (a - u, b - v),
                        ((0, 0), dict(U=(0, -1), D=(0, 1), L=(-1, 0), R=(1, 0))[key]),
                    )
                    if to[:2] != MOUTH:
                        exits.add(to)
                    elif to not in reached:
                        reached.add(to)
                        todo.append(to)
            self.assertEqual(wet, reached)
            self.assertEqual(
                exits, {(0, 29, 0, 18), *((92, 74, x, 0) for x in (23, 24, 25))}
            )

    def test_reciprocal_routes_from_the_river_in_rom_data(self):
        for ed in EDITIONS:
            self.assertEqual(distances(M["Coast"](game(ed)), (0, 29, 1, 18)), (317, 51))

    def test_continue_repairs_only_stale_view_and_is_idempotent(self):
        with TemporaryDirectory() as tmp:
            lib = Path(tmp) / "refresh.so"
            subprocess.run(
                [
                    "cc",
                    "-std=c99",
                    "-shared",
                    "-fPIC",
                    "-Wall",
                    "-Werror",
                    PACK / "continuar.c",
                    "-o",
                    lib,
                ],
                check=True,
            )
            refresh = ctypes.CDLL(str(lib)).refresh
            refresh.restype = None
            grid = (ctypes.c_ushort * 682)(*M["blocks"]())
            for key, x, y in [
                (0x1D00, 0, 16),
                (0x4A5C, 24, 0),
                (0x1E00, 0, 16),
                (0x1D00, 30, 30),
            ]:
                for stale in (0x3FF, 0x1170, 0x15F9, 0x751):
                    view = (ctypes.c_ushort * 256)(*([stale] * 256))
                    view[:3] = [x, y, key]
                    expected = list(view)
                    for j in range(14):
                        for i in range(15):
                            at = 26 + j * 15 + i
                            a, b = x + i - 7, y + j - 7
                            if key == 0x1D00 and (a, b) == (0, 18) and stale == 0x15F9:
                                expected[at] = 0x1170
                            if key == 0x1D00 and a < 0 and stale == 0x3FF:
                                expected[at] = grid[22 * (b + 1) + a]
                            if (
                                key == 0x4A5C
                                and b < 0
                                and 17 <= a < 31
                                and stale in (0x3FF, 0x1170)
                            ):
                                expected[at] = grid[22 * (b + 31) + a - 17]
                    for _ in range(2):
                        refresh(view, grid)
                        self.assertEqual(list(view), expected)

    def check_scroll(self, frame, step, key):
        # Same piece of cliff (west) or reef (south) in all six captures.
        box = {
            "L": (35, 4, 95, 35),
            "R": (51, 4, 111, 35),
            "U": (150, 27, 167, 39),
            "D": (150, 43, 167, 55),
        }[key]
        dx, dy = {"L": (1, 0), "R": (-1, 0), "U": (0, 1), "D": (0, -1)}[key]
        shifts = []
        for tag in [
            "antes",
            "quadro-09",
            "quadro-12",
            "quadro-15",
            "quadro-18",
            "depois",
        ]:
            pic = frame(f"passo-{step:03}-{tag}.png")
            if not shifts:
                pixels = pic.crop(box).tobytes()
            matches = [
                i
                for i in range(17)
                if pic.crop(
                    tuple(v + i * d for v, d in zip(box, (dx, dy, dx, dy)))
                ).tobytes()
                == pixels
            ]
            self.assertEqual(len(matches), 1)
            shifts.extend(matches)
        self.assertEqual(shifts, sorted(shifts))
        self.assertEqual((shifts[0], shifts[-1]), (0, 16))
        self.assertGreater(len(set(shifts)), 2)

    def check_segment(self, c, row, z, cursor, pos):
        def frame(name):
            pic = Image.open(BytesIO(z.read("blobs/" + row["files"][name])))
            self.assertEqual((pic.format, pic.size), ("PNG", (240, 160)))
            return pic.convert("RGB")

        steps = row["steps"]
        track = row["track"]
        borders = []
        points = {cursor: pos}
        self.assertEqual(tuple(track[0][:4]), pos)
        for n, (key, index) in enumerate(steps, 1):
            self.assertEqual(key, PATH[cursor + n - 1])
            a, b = track[index - 1 : index + 1]
            self.assertEqual(a[:6], [*pos, 8, c.word(pos)])
            self.assertIn(
                [dict(U=64, D=128, L=32, R=16)[key], 1, 5], row["inputs"][a[-1] : b[-1]]
            )
            pos = c.step(pos, key)
            self.assertEqual(b[:6], [*pos, 8, c.word(pos)])
            points[cursor + n] = pos
            if a[:2] != b[:2]:
                self.check_scroll(frame, n, key)
                borders.append(key)
            if min(cursor + n, 64 - cursor - n) in (4, 5, 31, 32):
                water = {
                    frame(f"agua-{cursor + n}-{ph}.png")
                    .crop((74, 72, 90, 88))
                    .tobytes()
                    for ph in range(8)
                }
                self.assertGreaterEqual(len(water), 3)
        for name, values in row["atlas"].items():
            g, m, x, y, u, v, s, left, top = values
            k = (
                cursor + len(steps)
                if name.startswith("borda-")
                else int(name.split("-")[1])
            )
            self.assertEqual((g, m, x, y), points[k])
            self.assertEqual((u, v), gps(c, points[k]))
            self.assertEqual(s, int(name.endswith("2x")))
            pic = frame(name + ".png")
            px, py = 8 + (s + 1) * (u - left), 24 + (s + 1) * (v - top)
            self.assertEqual(pic.getpixel((px, py)), (0, 255, 255))
            self.assertEqual(pic.getpixel((px - 3, py)), (255, 33, 33))
        return pos, borders

    def test_controller_scroll_atlas_and_cold_continues(self):
        path = PROOF / "campo.zip"
        self.assertEqual(
            digest(path.read_bytes()),
            "e307ef22938013b5d5fb16f962c3cd5e04e7e81bd265a9fd737fd7777f78b4e5",
        )
        later = ROOT / "Aqui/provas-ia2-gen1-4/fallarbor-234/rota114/campo.zip"
        with (
            ZipFile(path) as z,
            ZipFile(PROOF.parent / "provas.zip") as early,
            ZipFile(later) as old,
        ):
            names = z.namelist()
            self.assertEqual(len(names), len(set(names)))
            rows = {
                n: json.loads(z.read(n)) for n in names if n.endswith("/registro.json")
            }
            blobs = {sha for r in rows.values() for sha in r["files"].values()}
            self.assertEqual(
                set(names) - rows.keys(), {"blobs/" + sha for sha in blobs}
            )
            for sha in blobs:
                self.assertEqual(digest(z.read("blobs/" + sha)), sha)
            for ed in EDITIONS:
                c = M["Coast"](game(ed))
                for case in ("sem", "com", "oeste", "volta"):
                    young = case in ("sem", "com")
                    seed = (
                        early.read(f"{ed}/{case}/rio.sav")
                        if young
                        else old.read(f"{ed}/{case}.sav")
                    )
                    cursor = 0
                    pos = START
                    borders = []
                    count = 0
                    for goal in (12, 24, 32, 40, 52, 64):
                        retry = (ed, case, cursor) == ("Normal", "sem", 12)
                        for attempt in range(1 + retry):
                            r = rows.pop(
                                f"{ed}/{case}/{cursor:03}-{attempt:02}/registro.json"
                            )
                            self.assertEqual(
                                (r["rom"], r["seed"], r["start"], r["attempt"]),
                                (PINS[ed], digest(seed), cursor, attempt),
                            )
                            if young:
                                self.assertEqual(r["team"][0][:2], [7, 5])
                                self.assertEqual(127 in r["team"][0][2], case == "com")
                            end, changes = self.check_segment(c, r, z, cursor, pos)
                            if retry and not attempt:
                                self.assertEqual(
                                    (r["status"], r["saves"]), ("encontro", {})
                                )
                                self.assertIn("passo-008-batalha.png", r["files"])
                                continue
                            self.assertEqual(
                                (r["status"], cursor + len(r["steps"])), ("salvo", goal)
                            )
                            self.assertEqual(tuple(r["saves"]["local"][:5]), (*end, 8))
                            self.assertEqual(
                                tuple(r["track"][r["saves"]["local"][5]][:5]), (*end, 8)
                            )
                            fresh = z.read("blobs/" + r["files"]["local.sav"])
                            backup, active = slots(fresh)
                            self.assertEqual(backup, slots(seed)[1])
                            g, m, x, y = end
                            self.assertEqual(
                                unpack_from("<HHBB", active[1], PAYLOAD), (x, y, g, m)
                            )
                            seed, pos, cursor = fresh, end, goal
                            count += len(r["atlas"])
                            borders.extend(changes)
                    self.assertEqual((pos, borders, count), (START, list("LDUR"), 52))
            self.assertFalse(rows)
