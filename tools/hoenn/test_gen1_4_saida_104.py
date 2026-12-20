"""Saída de Surf junto ao barco da Rota 104 nas duas edições."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import which
from struct import pack_into, unpack_from
from unittest import TestCase

from PIL import Image

from gen1_4_downloads import rom_at_layer
from zipfile import ZipFile
from test_route114_surf import identity
from water_path_saves import FLAGS, PAYLOAD, slots

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-saida-104"
PROOF = ROOT / "Aqui/provas-gen1-4/ia3/saida-104"
BUILD = run_path(str(PACK / "montar.py"))
from campanha import Campaign

ROUTE, COAST = (0, 19), (93, 93)
BOAT = (*ROUTE, 2, 47)
MOUTH = (*ROUTE, 0, 47)
ARM = (*COAST, 31, 20)
JUNCTION = (*COAST, 17, 20)
BUTTONS = {"L": (32, -1, 0), "R": (16, 1, 0), "U": (64, 0, -1), "D": (128, 0, 1)}


class Saida104(TestCase):
    def test_porymap_edits_and_reciprocal_native_connections(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                raw = rom_at_layer(ROOT, ed, PACK.name)
                base = BUILD["parent"](raw, ed)
                self.assertEqual(BUILD["install"](base, ed), raw)
                if which("arm-none-eabi-as") and which("arm-none-eabi-objcopy"):
                    code = BUILD["assemble"]()
                    self.assertEqual(raw[0x51ED00 : 0x51ED00 + len(code)], code)
                old, game = Campaign(base), Campaign(raw)
                for key, lid, direction, off, other, columns, start in (
                    (ROUTE, 20, "left", 27, COAST, [(0, 0x1570), (1, 0x15F9)], 45),
                    (COAST, 1514, "right", -27, ROUTE, [(31, 0x15F9)], 18),
                ):
                    self.assertEqual(game.lids[key], lid)
                    expected = old.map(key)
                    expected["connections"].append(
                        dict(direction=direction, offset=off, map=old.ids[other])
                    )
                    self.assertEqual(game.map(key), expected)
                    desc, grid, border, bank = old.layout(lid)
                    edited = bytearray(grid)
                    for x, original in columns:
                        for y in range(start, start + 5):
                            at = 2 * (y * desc["width"] + x)
                            self.assertEqual(unpack_from("<H", grid, at)[0], original)
                            pack_into("<H", edited, at, 0x1170)
                    if key == ROUTE:
                        edge = [
                            y
                            for y in range(desc["height"])
                            if not unpack_from("<H", edited, 2 * desc["width"] * y)[0]
                            & 0xC00
                        ]
                        self.assertEqual(edge, list(range(45, 50)))
                    self.assertEqual(
                        game.layout(lid), (desc, bytes(edited), border, bank)
                    )

    def test_controller_roundtrips_and_real_batteries(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                folder = PROOF / ed
                report = json.loads((folder / "campo.json").read_bytes())
                raw = rom_at_layer(ROOT, ed, PACK.name)
                self.assertEqual(report["rom"], sha256(raw).hexdigest())
                self.assertEqual(
                    report["base"], sha256(BUILD["parent"](raw, ed)).hexdigest()
                )
                self.check_steps(report)
                saves = {
                    "antigo": BOAT,
                    "rota104": MOUTH,
                    "petalburg": ARM,
                    "retorno": BOAT,
                }
                self.check_media(folder, report, saves)
                self.assertNotEqual(
                    report["saves"]["antigo"], report["saves"]["retorno"]
                )
                self.assertNotEqual(
                    report["views"]["antes"][1], report["views"]["aberto"][1]
                )
                self.assertEqual(tuple(report["views"]["braco"][0]), JUNCTION)

                west = folder / "oeste"
                back = json.loads((west / "campo.json").read_bytes())
                for k in ("base", "rom"):
                    self.assertEqual(report[k], back[k])
                end = (*COAST, 30, 20)
                self.check_media(
                    west, back, {"fora": (*COAST, 22, 20), "oeste": end, "retorno": end}
                )
                self.assertEqual(
                    back["steps"][17], [list(end), "R", list(end), 0x15F9, 3]
                )
                self.assertEqual(
                    [tuple(t[2]) for t in back["steps"][18:]], [ARM, MOUTH, ARM, end]
                )
                self.assertTrue(all(t[3] == 0x1170 for t in back["steps"][18:]))
                self.assertNotEqual(
                    back["views"]["oeste"][1], back["views"]["aberto"][1]
                )

    def check_media(self, folder, report, saves):
        self.assertTrue(set(saves) <= set(report["views"]))
        self.assertEqual(set(report["saves"]), set(saves))
        for name, (g, n, x, y) in saves.items():
            data = (folder / (name + ".sav")).read_bytes()
            self.assertEqual(len(data), 131072)
            self.assertEqual(
                report["saves"][name], [[g, n, x, y], sha256(data).hexdigest()]
            )
            self.assertEqual(
                unpack_from("<hhBB", slots(data)[1][1], PAYLOAD), (x, y, g, n)
            )
        for name, (pos, digest) in report["views"].items():
            path = folder / (name + ".png")
            self.assertEqual(digest, sha256(path.read_bytes()).hexdigest())
            with Image.open(path) as frame:
                self.assertEqual(frame.size, (240, 160))
                self.assertGreater(len(frame.getcolors(65536)), 10)
            if name in saves:
                self.assertEqual(tuple(pos), saves[name])

    def test_consecutive_saves_preserve_party_progress_and_surf(self):
        for ed in ("Normal", "Hard"):
            with ZipFile(
                PACK.parent / "gen1-4-mar-aberto" / "provas" / (ed + ".zip")
            ) as z:
                seed = slots(z.read("barco-depois.sav"))[1]
            first = seed[1][PAYLOAD:]
            self.assertEqual(first[0x234], 6)
            # As duas viagens começam na mesma bateria do braço.
            for branch in (
                ("retorno",),
                ("oeste/fora", "oeste/oeste", "oeste/retorno"),
            ):
                previous = seed
                for name in ("antigo", "rota104", "petalburg", *branch):
                    old, current = slots((PROOF / ed / (name + ".sav")).read_bytes())
                    self.assertEqual(old, previous)
                    previous = current
                    block = current[1][PAYLOAD:]
                    self.assertEqual((block[0x15F5], block[0x15FB] & 15), (245, 1))
                    self.assertEqual(block[0x234], 6)
                    for i in range(0x238, 0x490, 100):
                        member, friendship = identity(first[i : i + 100])
                        saved, value = identity(block[i : i + 100])
                        self.assertEqual(member, saved)
                        self.assertIn(value - friendship, (0, 1, 2))
                    expected = bytearray(first[FLAGS])
                    if name not in ("antigo", "rota104"):
                        # A mudança de mapa consome a chamada pendente de Scott.
                        self.assertTrue(expected[0x72 // 8] & 4)
                        expected[0x72 // 8] &= ~4
                    self.assertEqual(block[FLAGS], expected)

    def test_gps_on_existing_arm_at_both_zooms(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            data = json.loads((folder / "atlas.json").read_bytes())
            self.assertEqual(
                data["rom"], sha256(rom_at_layer(ROOT, ed, PACK.name)).hexdigest()
            )
            for slot, point in (("rota104", 19), ("petalburg", 976)):
                row = data["positions"][slot]
                self.assertEqual(
                    [k for k, _, _ in row["inputs"] if k != 128], [8, 1, 256, 2, 2]
                )
                for zoom in (1, 2):
                    label = f"atlas-{zoom}x"
                    values, digest = row["frames"][label]
                    self.assertEqual(
                        values, [point, point, 0x5E13, 1, 0x5E13, zoom - 1]
                    )
                    png = folder / f"{slot}-{label}.png"
                    self.assertEqual(sha256(png.read_bytes()).hexdigest(), digest)
                    with Image.open(png) as frame:
                        self.assertEqual(frame.size, (240, 160))

    def test_return_scroll_keeps_the_departing_sea_column(self):
        # During a rightward crossing the six remaining pixels at the west
        # edge still belong to Route 38. Keep the map-name panel out of the crop.
        water = {(33, 41, 123), (41, 57, 123), (66, 74, 132)}
        reef = {
            (16, 24, 82),
            (24, 33, 90),
            (74, 74, 115),
            (82, 82, 140),
            (107, 107, 140),
        }
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            for row in range(45, 50):
                with self.subTest(ed=ed, row=row):
                    with Image.open(folder / f"R{row}-durante.png") as frame:
                        strip = frame.convert("RGB").crop((0, 32, 6, 160))
                        colors = {rgb for _, rgb in strip.getcolors(6 * 128)}
                        self.assertLessEqual(colors, water | reef)
                        self.assertTrue(water & colors)
                        self.assertTrue(reef & colors)

    def check_steps(self, report):
        position = BOAT
        seen, blocked, buttons = [], [], []
        for src, d, target, word, tries in report["steps"]:
            self.assertEqual(tuple(src), position)
            key, dx, dy = BUTTONS[d]
            self.assertIn(tries, (1, 2, 3))
            buttons.extend([key] * tries)
            if target == src:
                self.assertEqual(tries, 3)
                blocked.append((position, d, word))
                continue
            self.assertEqual(word, 0x1170)
            g, n, x, y = src
            if src[:2] != target[:2]:
                row = y if d == "L" else y + 27
                label = f"{d}{row}"
                seen.append((position, d, tuple(target)))
                self.assertIn(report["crossings"][label], range(7, 86))
                views = report["views"]
                self.assertEqual(views[label + "-durante"][0], target)
                self.assertEqual(views[label + "-antes"][0], src)
                self.assertEqual(views[label + "-depois"][0], target)
                self.assertEqual(
                    len(
                        {
                            views[label + "-" + phase][1]
                            for phase in ("antes", "durante", "depois")
                        }
                    ),
                    3,
                )
            else:
                self.assertEqual(target, [g, n, x + dx, y + dy])
            position = tuple(target)
        self.assertEqual(position, BOAT)
        self.assertEqual(
            buttons,
            [k for k, frames, rest in report["inputs"] if (frames, rest) == (7, 0)],
        )
        self.assertIn(list(JUNCTION), [s[2] for s in report["steps"]])
        self.assertEqual(
            blocked,
            [
                (BOAT, "L", 0x15F9),
                ((*ROUTE, 0, 45), "U", 0x1570),
                ((*COAST, 31, 18), "U", 0x15F9),
                ((*ROUTE, 0, 49), "D", 0x1570),
                ((*COAST, 31, 22), "D", 0x15F9),
            ],
        )
        expected = []
        for y in range(45, 50):
            a, b = (*ROUTE, 0, y), (*COAST, 31, y - 27)
            expected.extend([(a, "L", b), (b, "R", a)])
        self.assertCountEqual(seen, expected)
