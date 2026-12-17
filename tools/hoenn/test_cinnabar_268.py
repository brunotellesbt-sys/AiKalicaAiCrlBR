"""Conferência independente da extremidade do cais depois dos PRs 264 a 268."""

import json
import unittest
from io import BytesIO
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from zipfile import ZipFile

from PIL import Image

from gen1_4_downloads import rom_at_layer
from water_path_saves import EDITIONS, FLAGS, PAYLOAD, digest, slots

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "Aqui/provas-gen1-4/ia3/cinnabar-268"
OLD = ROOT / "Aqui/provas-ia2-gen1-4/recuo"
LAYER = "gen1-4-paginas-estojo"
MANIFEST = json.loads((ROOT / "mods/hoenn" / LAYER / "manifest.json").read_bytes())
PARTY = run_path(str(ROOT / "Aqui/ia6-kanto/golpes-rivais/partidas.py"))["party"]
TIP, SEA = (5, 15), (4, 15)
CELLS = [(x, y) for x in (4, 5) for y in range(11, 16)]
OLD_WORDS = [0x7E4, 0x7EA, 0x7ED, 0x7EF, 0xF3F8, 0x7E5, 0x7EB, 0x7E2, 0x7F0, 0xF3F9]
WORDS = [0x112C] * 4 + [0x112B] + OLD_WORDS[:5]
# Each SAVE records the last observation before closing and the first on restart.
ROUTES = {
    "ponta": ([TIP] * 4 + [SEA] * 3, {"madeira": 2, "embarque": 5}),
    "surf": (
        [SEA, TIP, TIP, TIP, SEA]
        + [(4, y) for y in (14, 13, 12, 11, 11, 11, 12, 13, 14)]
        + [SEA] * 4,
        {"sob": 3, "norte": 10, "volta": 16},
    ),
}


def window(block):
    px, py = unpack_from("<hh", block)
    return [
        unpack_from("<H", block, 0x34 + 2 * ((y - py + 7) * 15 + x - px + 7))[0]
        for x, y in CELLS
    ]


class Cinnabar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = ZipFile(HERE / "campo.zip")
        cls.addClassCleanup(cls.proof.close)
        cls.source = ZipFile(OLD / "campo.zip")
        cls.addClassCleanup(cls.source.close)

    def record(self, ed, tag):
        return json.loads(self.proof.read(f"{ed}/{tag}/registro.json"))

    def blob(self, row, name):
        sha = row["files"][name]
        data = self.proof.read("blobs/" + sha)
        self.assertEqual(digest(data), sha)
        return data

    def test_compiled_coast_and_every_observation(self):
        terrain = run_path(str(ROOT / "mods/hoenn/gen1-4-recuo/montar.py"))["terrain"]
        for ed in EDITIONS:
            data = rom_at_layer(ROOT, ed, LAYER)
            self.assertEqual(digest(data), MANIFEST[ed]["rom_sha256"])
            w, _, start = terrain(data, 37, 8)
            self.assertEqual(
                [unpack_from("<H", data, start + 2 * (w * y + x))[0] for x, y in CELLS],
                WORDS,
            )
            for tag, (route, saves) in ROUTES.items():
                row = self.record(ed, tag)
                self.assertEqual(
                    (row["edition"], row["rom"], row["badges"]),
                    (ed, digest(data), [255] * 3),
                )
                self.assertEqual(row["saves"], saves)
                self.assertEqual(len(row["track"]), len(route))
                cursor = 0
                for i, (state, xy) in enumerate(zip(row["track"], route)):
                    mode, height = (1, 3) if tag == "ponta" and i < 4 else (8, 1)
                    self.assertEqual(state[:6], [37, 8, *xy, mode, height])
                    self.assertEqual(state[7], WORDS)
                    end = state[6]
                    self.assertLessEqual(cursor, end)
                    commands = row["inputs"][cursor:end]
                    if i in saves.values():
                        self.assertEqual(
                            commands,
                            [[8, 2, 90]]
                            + [[128, 1, 12]] * 6
                            + [[1, 2, n] for n in (120, 150, 700)],
                        )
                    elif tag == "ponta" and i in (1, 3):
                        self.assertEqual(commands, [[32, 20, 42]])
                    elif tag == "ponta" and i == 4:
                        self.assertEqual(
                            commands, [[1, 1, 65], [1, 1, 55], [1, 1, 55], [0, 1, 150]]
                        )
                    elif i and xy != route[i - 1]:
                        x, y = route[i - 1]
                        key = {(1, 0): 16, (-1, 0): 32, (0, -1): 64, (0, 1): 128}[
                            (xy[0] - x, xy[1] - y)
                        ]
                        if i == 13:
                            self.assertEqual(
                                commands[1:], [[0, 1, 700]] + [[2, 1, 55]] * 13
                            )
                            commands = commands[:1]
                        self.assertIn(commands, ([[key, 3, 44]], [[key, 3, 44]] * 2))
                    else:
                        self.assertEqual(
                            commands, [[0, 1, 210]] if i == len(route) - 1 else []
                        )
                    cursor = end
                self.assertEqual(cursor, len(row["inputs"]))

    def test_batteries_preserve_height_camera_party_flags_and_previous_slot(self):
        for ed in EDITIONS:
            for tag, (route, saves) in ROUTES.items():
                row = self.record(ed, tag)
                seed = self.source.read(f"{ed}/{tag}-base.sav")
                self.assertEqual(row["seed"], digest(seed))
                active = slots(seed)[1]
                first = active[1][PAYLOAD:]
                self.assertEqual(window(first), OLD_WORDS)
                self.assertEqual(unpack_from("<hhBB", first), (*SEA, 37, 8))
                self.assertEqual(first[0x15FB] & 15, 3 if tag == "ponta" else 1)
                self.assertEqual(first[0x234], 6)
                self.assertEqual(
                    json.loads(json.dumps(PARTY(first[0x238:0x490]))), row["team"]
                )
                for label, i in saves.items():
                    previous, new = slots(self.blob(row, label + ".sav"))
                    self.assertEqual(previous, active)
                    active = new
                    b = new[1][PAYLOAD:]
                    self.assertEqual(unpack_from("<hhBB", b), (*route[i], 37, 8))
                    self.assertEqual(
                        unpack_from("<HH", b, 0x1600), tuple(c + 7 for c in route[i])
                    )
                    self.assertEqual(
                        (b[0x15F5], b[0x15FB] & 15),
                        (243, 3) if label == "madeira" else (245, 1),
                    )
                    self.assertEqual(window(b), WORDS)
                    self.assertEqual(b[0x234:0x490], first[0x234:0x490])
                    flags = bytearray(first[FLAGS])
                    if label == "volta":
                        # Scott's call on the way back consumes exactly flag 0x72.
                        self.assertTrue(flags[0x72 // 8] & 4)
                        flags[0x72 // 8] &= ~4
                    self.assertEqual(b[FLAGS], flags)

    def test_archived_native_frames_match_the_two_levels_and_gallery(self):
        self.assertEqual(
            digest((HERE / "campo.zip").read_bytes()),
            "e72d27daf6475ab609917dff9fb731dd4bc6b978127ed262533f436db0b4a9d4",
        )
        for ed in EDITIONS:
            for tag, (_, saves) in ROUTES.items():
                row = self.record(ed, tag)
                expected = {
                    "entrada.png",
                    "fim.png",
                    "pausa-13.png" if tag == "surf" else "pergunta.png",
                }
                for label in saves:
                    expected.update(
                        label + suffix
                        for suffix in ("-antes.png", "-continue.png", ".sav")
                    )
                self.assertEqual(set(row["files"]), expected)
                for name in expected:
                    if name.endswith(".sav"):
                        continue
                    raw = self.blob(row, name)
                    with Image.open(BytesIO(raw)) as frame:
                        self.assertEqual(frame.size, (240, 160))
                        if name == "entrada.png":
                            with Image.open(OLD / ed / (tag + "-atual.png")) as ref:
                                self.assertEqual(
                                    frame.convert("RGB").tobytes(),
                                    ref.convert("RGB").tobytes(),
                                )
                    if (
                        name.endswith("-continue.png")
                        or name == "pergunta.png"
                        or (ed == "Normal" and name == "pausa-13.png")
                    ):
                        self.assertEqual((HERE / f"{ed}-{name}").read_bytes(), raw)

    def test_downloads_and_browser_on_local_and_public_player(self):
        for path in ("local.json", "pages.json"):
            report = json.loads((HERE / path).read_bytes())
            self.assertIs(report["passed"], True)
            self.assertIs(report["bundled_mgba"], True)
            checks = {r["file"]: r for r in report["checks"]}
            self.assertEqual(len(checks), 5)
            self.assertEqual(len(report["checks"]), 5)
            for ed in EDITIONS:
                name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
                row = checks[name]
                self.assertEqual(row["actual_game_name"], name)
                for key in ("download_sha256", "rom_sha256"):
                    self.assertEqual(row[key], MANIFEST[ed]["rom_sha256"])
                self.assertEqual(row["downloaded_bytes"], 33554432)
                self.assertGreater(row["native_frames"], 0)
                self.assertEqual(
                    row["atlas"]["sha256"],
                    digest(
                        (
                            ROOT / "mods/hoenn/gen1-4-lavender-lunar/mapa.png"
                        ).read_bytes()
                    ),
                )
