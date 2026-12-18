"""Conferir o Atlas e repetir os passos arquivados sem revisitar a campanha."""

from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from PIL import Image
from pathlib import Path
from runpy import run_path
import unittest
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-atlas-oeste"
PROOF = ROOT / "Aqui/alerta-visual-234/ia1/atlas-oeste/provas.zip"
META = json.loads((PACK / "manifest.json").read_bytes())
M = run_path(str(PACK / "montar.py"))
Coast = run_path(str(ROOT / "Aqui/provas-gen1-4/ia3/rota114/costa.py"))["Coast"]
from atlas_journey import read, palette
settlements = M["ART"]["settlements"]
TOWNS = M["ART"]["TOWNS"]
caves = M["ART"]["caves"]


class West(unittest.TestCase):
    def test_patches(self):
        for ed in META:
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            self.assertEqual(base, rom_at_layer(ROOT, ed, "gen1-4-porto-celadon"))
            self.assertEqual(M["install"](base, ed), rom)
            with Image.open(BytesIO(M["chart"](rom))) as chart, Image.open(
                PACK / "mapa.png"
            ) as preview:
                self.assertEqual(chart.size, preview.size)
                self.assertEqual(chart.tobytes(), preview.tobytes())
            self.assertEqual(
                sha256((PACK / "mapa.png").read_bytes()).hexdigest(), META[ed]["atlas_sha256"]
            )
            self.assertEqual(len(rom), 32 * 1024**2)

    def test_three_ports_and_straight_sides(self):
        rom = rom_at_layer(ROOT, "Normal", PACK.name)
        other = rom_at_layer(ROOT, "Hard", PACK.name)
        self.assertEqual(palette(rom), palette(other))
        self.assertEqual(len({tuple(palette(rom)[i : i + 3]) for i in (27, 39, 42, 45)}), 4)
        locations = list(settlements(rom))
        self.assertEqual(len(locations), 34)
        self.assertEqual(locations, list(settlements(other)))
        for z in (1, 2):
            a = read(rom, z)
            self.assertEqual(a, read(other, z))

            def cell(x, y, expected):
                for row in range(y * z, (y + 1) * z):
                    offset = row * 224 * z + x * z
                    self.assertEqual(list(a[offset : offset + z]), [expected] * z, (z, x, y))

            used = set()
            before = read(M["parent"](rom, "Normal"), z)
            # Nenhuma transição escura, nem a borda das cavernas, pode
            # desaparecer atrás de um símbolo ou na limpeza da arte antiga.
            for i in caves(before, z):
                self.assertEqual(a[i], before[i], (z, i))
            for i, v in enumerate(before):
                x, y = i % (224 * z) // z, i // (224 * z) // z
                # Em Sevii, o centro urbano pode ocupar terra. Nenhum ponto
                # de terra vira água e nenhuma linha marítima recebe um bloco.
                if x >= 130 and v in (3, 4, 5, 6, 7, 8, 10, 11, 12):
                    self.assertIn(a[i], (3, 4, 5, 6, 7, 8, 10, 11, 12, 13), (z, x, y))
                    if a[i] == 13:
                        self.assertTrue(
                            any(l <= x < l + w and t <= y < t + h for _, l, t, w, h in locations),
                            (z, x, y),
                        )
                if x >= 130 and v == 2:
                    self.assertIn(a[i], (1, 2) if y in (60, 62, 63) else (2,), (z, x, y))
            for x, y in [(162, 98), (162, 99), (162, 100), (196, 94), (196, 95), (196, 98), (195, 80)]:
                self.assertIn(a[(y * z) * 224 * z + x * z], range(3, 13))
            for key, x, y, w, h in locations:
                if key == (0, 5):
                    self.assertEqual((w, h), (8, 4))
                if key == (0, 3):
                    self.assertEqual((w, h), (5, 7))
                if key == (37, 10):
                    self.assertEqual((w, h), (7, 7))
                if key[0] == 37 and key[1] >= 12:
                    self.assertLessEqual(max(w, h), 3)
                for i in range(w):
                    for j in range(h):
                        self.assertNotIn((x + i, y + j), used)
                        used.add((x + i, y + j))
                        border = min(w, h) >= 4 and min(i, j, w - i - 1, h - j - 1) == 0
                        color = 15 if border else 9 if key in TOWNS else 13
                        cell(x + i, y + j, color)
            for x, y in [(96, 40), (87, 6), (18, 96)]:
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        self.assertNotIn((x + i, y + j), used)
                        cell(x + i, y + j, 14 if i or j else 2)

    def test_shore_and_surf(self):
        rom = rom_at_layer(ROOT, "Normal", PACK.name)
        for z in (1, 2):
            a = read(rom, z)

            def region(x0, y0, x1, y1):
                return {
                    a[y * 224 * z + x]
                    for x in range(x0 * z, (x1 + 1) * z)
                    for y in range(y0 * z, (y1 + 1) * z)
                }

            self.assertEqual(region(13, 65, 29, 65), {2})
            self.assertEqual(region(21, 66, 23, 66), {2})
            for rect in (
                (14, 66, 20, 66),
                (14, 67, 23, 68),
                (98, 33, 100, 36),
                (16, 84, 16, 93),
                (17, 98, 17, 100),
                (116, 60, 120, 60),
                (123, 60, 133, 60),
                (135, 60, 135, 60),
                (203, 62, 203, 63),
                (109, 74, 113, 74),
            ):
                self.assertNotIn(2, region(*rect), (z, rect))
            # A estrada passa sem interrupção da borda sul de Rustboro até
            # a borda oeste de Petalburg. O mar vira ao lado da estrada.
            self.assertLessEqual(region(18, 88, 20, 92), {10, 11})
            self.assertLessEqual(region(20, 92, 21, 95), {10, 11})
            self.assertLessEqual(region(16, 88, 17, 92), {3, 4, 5})
            # Canal de Celadon a Vermilion, em L.
            for rect in ((64, 29, 65, 29), (65, 29, 65, 39), (65, 39, 73, 39)):
                self.assertEqual(region(*rect), {2}, (z, rect))
            for rect in ((11, 94, 19, 94), (20, 97, 23, 97), (19, 100, 19, 101), (14, 101, 19, 101)):
                self.assertEqual(region(*rect), {2}, (z, rect))

    def test_native_routes(self):
        with ZipFile(PROOF) as proof:
            for ed, meta in META.items():
                coast = Coast(rom_at_layer(ROOT, ed, PACK.name))
                for case, length in (("0", 506), ("1", 32), ("2", 72), ("rio", 252), ("pontos", 0)):
                    prefix = f"{ed}/{case}/"
                    r = json.loads(proof.read(prefix + "registro.json"))
                    self.assertEqual(r["rom"], meta["rom_sha256"])
                    for name, row in r["atlas"].items():
                        self.assertEqual(row[:6], r["atlas"][name[:-2] + "2x"][:6])
                    if not length:
                        self.assertEqual(len(r["atlas"]), 30)
                        for name, pin in (
                            ("37-44", (87, 6)),
                            ("0-19", (18, 96)),
                            ("76-48", (87, 6)),
                            ("76-49", (18, 96)),
                            ("0-13", (32, 67)),
                            ("0-29", (22, 70)),
                            ("0-30", (17, 77)),
                            ("96-6", (97, 35)),
                            ("37-12", (135, 39)),
                            ("37-13", (167, 41)),
                            ("37-14", (202, 49)),
                            ("37-15", (156, 67)),
                            ("37-16", (193, 79)),
                            ("37-17", (162, 102)),
                            ("37-18", (196, 97)),
                        ):
                            self.assertEqual(tuple(r["atlas"][name + "-atlas-1x"][4:6]), pin)
                        continue
                    pos = origin = tuple(r["track"][0][:4])
                    self.assertEqual(len(r["course"]), length)
                    for key, i in r["course"]:
                        pos = coast.step(pos, key)
                        self.assertEqual(r["track"][i][:6], [*pos, 8, coast.word(pos)])
                    self.assertEqual(pos, origin)
                    for name, digest in r["files"].items():
                        self.assertEqual(sha256(proof.read(prefix + name)).hexdigest(), digest)
                prefix = f"{ed}/legado/"
                r = json.loads(proof.read(prefix + "registro.json"))
                self.assertEqual((r["before"], r["after"]), (meta["parent_sha256"], meta["rom_sha256"]))
                self.assertEqual(
                    Counter(s["old"] != s["current"] for s in r["saves"]), {True: 8, False: 4}
                )
                for sample in r["saves"]:
                    tag = "%d-%d" % tuple(sample["room"])
                    for filename, field in [(tag, "source"), (tag + "-retorno", "returned")]:
                        self.assertEqual(
                            sha256(proof.read(prefix + filename + ".sav")).hexdigest(), sample[field]
                        )
