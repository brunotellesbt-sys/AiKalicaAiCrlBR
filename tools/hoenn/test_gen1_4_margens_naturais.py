"""Margens da foto da Rota 97, cache do Continue e travessias consecutivas."""

import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image
from water_path_saves import FLAGS, PAYLOAD, slots

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-margens-naturais"
BEFORE = ROOT / "Aqui/provas-gen1-4/ia3/recifes-vermilion"
BUILD = run_path(str(PACK / "montar.py"))
from campanha import Campaign, pointer


class Margens(TestCase):
    def test_closed_forest_and_unchanged_surf_behavior(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, PACK.name)
                prior = BUILD["parent"](rom, ed)
                self.assertEqual(BUILD["install"](prior, ed), rom)
                old, new = Campaign(prior), Campaign(rom)
                self.assertEqual(old.map((96, 12)), new.map((96, 12)))
                self.assertEqual(old.layout(509), new.layout(509))
                a, b = (g.layout(1837)[1] for g in (old, new))
                diffs = []
                for y in range(80):
                    for x in range(76):
                        offset = 2 * (76 * y + x)
                        t, u = (unpack_from("<H", grid, offset)[0] for grid in (a, b))
                        if t == u:
                            continue
                        self.assertTrue(71 <= y < 80 and x < 35)
                        self.assertEqual(t & 0xC00, u & 0xC00)
                        self.assertLess(u & 1023, 0x280)
                        diffs.append((x, y, t, u))
                self.assertEqual(len(diffs), 93)
                self.assertCountEqual(diffs, BUILD["cells"](old))
                self.assertEqual(
                    [d for d in diffs if not d[2] & 0xC00],
                    [
                        (18, 75, 0x112B, 0x1129),
                        (25, 75, 0x112C, 0x1128),
                        (18, 76, 0x112B, 0x112A),
                    ],
                )
                for lid in (509, 1837):
                    attributes = new.resources[new.banks[lid, 0].split("_")[1]][2]
                    self.assertEqual(
                        [attributes[4 * i] for i in range(0x128, 0x12D)], [0x15] * 5
                    )
                rows = [unpack_from("<76H", b, y * 152) for y in range(80)]
                for y in range(74, 80):
                    self.assertTrue(all(0x1128 <= t <= 0x112C for t in rows[y][18:26]))
                for x, y in [
                    (0, 74),
                    (2, 74),
                    (4, 74),
                    (6, 72),
                    (8, 72),
                    (10, 72),
                    (12, 72),
                    (14, 74),
                    (16, 76),
                    (26, 76),
                    (28, 74),
                    (30, 75),
                    (32, 77),
                ]:
                    self.assertEqual(rows[y][x : x + 2], (0x40E, 0x40F))
                    for j in range(y + 1, 79 if x >= 30 else 80):
                        self.assertEqual(
                            rows[j][x : x + 2],
                            (0x414, 0x415) if (j - y) % 2 else (0x41C, 0x41D),
                        )
                    if x >= 30:
                        self.assertEqual(rows[79][x : x + 2], (0x424, 0x425))
                # Barranco contínuo no lugar das copas sobre o mar. Não abrir praia.
                self.assertEqual(rows[74][16:18], (0x534, 0x67C))
                self.assertEqual(rows[74][26:28], (0x67A, 0x532))
                self.assertEqual(rows[75][17:19], (0x534, 0x1129))
                self.assertEqual(rows[75][25:27], (0x1128, 0x532))
                for row in rows[71:]:
                    self.assertFalse(
                        any(
                            0x10C <= t & 1023 <= 0x10E
                            or 0x114 <= t & 1023 <= 0x116
                            or t & 1023 in (5, 0x10A, 0x10B)
                            for t in row[:35]
                        )
                    )
                # A chamada anterior ainda recebe todos os demais destinos.
                at = BUILD["ADAPTER"]
                self.assertEqual(
                    rom[0x1A6F50:0x1A6F54], BUILD["common"]["call"](at, 0x1A6F50)
                )
                self.assertEqual(rom[at : at + 32], prior[0x516158:0x516178])
                left, right = new.layouts[1837], new.layouts[509]
                banks = [pointer(rom, lid + 16) for lid in (left, right)]
                self.assertEqual(len({rom[t : t + 12] for t in banks}), 1)
                self.assertEqual(
                    unpack_from("<5I", rom, at + 32),
                    tuple(
                        0x08000000 + p
                        for p in (left, banks[1], right, banks[0], 0x516159)
                    ),
                )

    def test_old_saves_surf_and_sixteen_crossings(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PACK / f"provas/{ed}.zip") as z:
                info = json.loads(z.read("prova.json"))
                self.assertEqual(
                    info["rom"], sha256(rom_at_layer(ROOT, ed, PACK.name)).hexdigest()
                )
                self.assertEqual(info["celulas"], 93)
                self.assertEqual(info["buffers"], [0] * 16)
                self.assertEqual(
                    info["travessias"], [[x, x + 32] for x in range(18, 26)]
                )
                self.assertCountEqual(
                    info["bloqueios"], [[x, y] for x in (18, 25) for y in range(75, 80)]
                )
                for version, tag in (("307", "antes"), ("308", "retorno")):
                    source = (BEFORE / ed / ("mata-" + tag + ".sav")).read_bytes()
                    self.assertEqual(
                        info["baterias"][version], sha256(source).hexdigest()
                    )
                    key = "divisa-" + version
                    saved = z.read(key + ".sav")
                    self.assertEqual(info["baterias"][key], sha256(saved).hexdigest())
                    older, recent = slots(saved)
                    self.assertEqual(older, slots(source)[1])
                    self.assertEqual(
                        unpack_from("<HHBB", recent[1], PAYLOAD), (57, 0, 37, 36)
                    )
                self.assertEqual(z.read("canto-307.png"), z.read("canto-308.png"))
                current = z.read("retorno.sav")
                self.assertEqual(info["save"], sha256(current).hexdigest())
                old, new = slots(current)
                self.assertEqual(old, slots(source)[1])
                block = new[1][PAYLOAD:]
                self.assertEqual(block[FLAGS], old[1][PAYLOAD:][FLAGS])
                self.assertEqual(unpack_from("<HHBB", block), (23, 75, 96, 12))
                self.assertEqual(unpack_from("<HH", block, 0x1600), (30, 82))
                self.assertEqual((block[0x15F5], block[0x15FB] & 15), (245, 1))
                self.assertEqual(z.read("continue-307.png"), z.read("continue-308.png"))
                for tag in (
                    "continue-308",
                    "oeste",
                    "leste",
                    "divisa-18",
                    "divisa-25",
                    "retorno",
                ):
                    with Image.open(BytesIO(z.read(tag + ".png"))) as image:
                        self.assertEqual(image.size, (240, 160))
                        self.assertGreater(len(image.getcolors(65536)), 20)
