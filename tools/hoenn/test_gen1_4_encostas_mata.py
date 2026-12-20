"""A prévia aprovada e o trecho jogável das duas margens da Rota 97."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import rom_at_layer
from water_path_saves import FLAGS, PAYLOAD, slots

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

PACK = ROOT / "mods/hoenn/gen1-4-encostas-mata"
DOCS = ROOT / "docs/design/encostas-mata"
BUILD = run_path(str(PACK / "montar.py"))
ART = run_path(str(PACK / "relevo.py"))
panorama = run_path(str(PACK / "panorama.py"))["panorama"]


def grid(game):
    b = game.layout(1837)[1]
    return [list(unpack_from("<76H", b, y * 152)) for y in range(80)]


class Encostas(TestCase):
    def test_terreno_e_bancos(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, PACK.name)
                prior = BUILD["parent"](rom, ed)
                self.assertEqual(BUILD["install"](prior, ed), rom)
                old, new = Campaign(prior), Campaign(rom)
                ART["check_slots"](old)
                self.assertEqual(old.map((96, 12)), new.map((96, 12)))
                self.assertEqual(old.layout(509), new.layout(509))
                before, after = grid(old), grid(new)
                changes = [
                    (x, y, t, u)
                    for y, (a, b) in enumerate(zip(before, after))
                    for x, (t, u) in enumerate(zip(a, b))
                    if t != u
                ]
                self.assertEqual(len(changes), 83)
                self.assertEqual(changes, BUILD["cells"](old))
                self.assertEqual(
                    [item for item in changes if not item[2] & 0xC00],
                    [(27, 73, 0x112B, 0x1239)],
                )
                for x, y, t, u in changes:
                    self.assertEqual(t & 0xFC00, u & 0xFC00)
                    self.assertTrue(71 <= y < 80 and (x < 18 or 26 <= x < 35))
                for addr in ART["PRIMARY"]:
                    a = pointer(rom, addr + 16)
                    self.assertEqual(
                        rom[a + 4 * 0x239 : a + 4 * 0x23A],
                        prior[a + 4 * 0x12B : a + 4 * 0x12C],
                    )
                    self.assertEqual(rom[a + 4 * 0x239], 0x15)
                for lid in (509, 1837):
                    name = new.banks[lid, 0].split("_")[1]
                    a, b = (game.resources[name][0] for game in (old, new))
                    self.assertEqual(a[: 0x1E6 * 32], b[: 0x1E6 * 32])
                    self.assertEqual(a[0x1F0 * 32 :], b[0x1F0 * 32 :])

    def test_copas_e_encostas(self):
        with (
            Image.open(DOCS / "depois.png") as expected,
            Image.open(DOCS.parent / "margens-naturais/previa.png") as reference,
        ):
            for ed in ("Normal", "Hard"):
                with self.subTest(edition=ed):
                    rom = rom_at_layer(ROOT, ed, PACK.name)
                    game = Campaign(rom)
                    image = panorama(game)
                    self.assertEqual(image.tobytes(), expected.convert("RGB").tobytes())
                    # As árvores grandes retêm cada pixel da copa. Só o solo
                    # das peças de contorno pode mudar ao redor das folhas.
                    before = grid(Campaign(BUILD["parent"](rom, ed)))
                    ART["preview"]["forest"](before)
                    old = reference.convert("RGB")
                    current = grid(game)
                    for y in range(71, 80):
                        for x in range(18):
                            if before[y][x] == current[y][x]:
                                region = (
                                    32 * x,
                                    32 * (y - 69),
                                    32 * x + 32,
                                    32 * (y - 68),
                                )
                                self.assertEqual(
                                    old.crop(region).tobytes(),
                                    image.crop(region).tobytes(),
                                )
                    # Leitura dos dois centros amarelos e da árvore original.
                    self.assertEqual(current[73][28:32], [0x63C, 0x62B, 0x62C, 0x533])
                    self.assertEqual(current[74][27:31], [0x63D, 0x40F, 0x41E, 0x41F])
                    self.assertEqual(
                        current[75][26:34],
                        [0x637, 0x63E, 0x63F, 0x630, 0x631, 0x40F, 0x40E, 0x635],
                    )
                    self.assertEqual(current[76][32:34], [0x41E, 0x41F])
                    box = (48, 178, 432, 326)
                    self.assertEqual(old.crop(box).tobytes(), image.crop(box).tobytes())
                    for box in [(888, 182, 904, 198), (1044, 262, 1060, 278)]:
                        self.assertNotEqual(
                            old.crop(box).tobytes(), image.crop(box).tobytes()
                        )
                    self.assertEqual(current[79][30:34], [0x424, 0x425] * 2)
                    for x, y in (
                        (14, 71),
                        (15, 72),
                        (16, 73),
                        (17, 74),
                        (32, 73),
                        (33, 74),
                    ):
                        self.assertEqual(current[y][x] & 1023, 0x232)
                        self.assertIn(current[y + 1][x] & 1023, (0x234, 0x235))

    def test_continue_e_travessia(self):
        for ed in ("Normal", "Hard"):
            with (
                self.subTest(edition=ed),
                ZipFile(PACK / f"provas/{ed}.zip") as z,
                ZipFile(BUILD["PREVIOUS"] / f"provas/{ed}.zip") as prev,
            ):
                info = json.loads(z.read("prova.json"))
                self.assertEqual(
                    info["rom"], sha256(rom_at_layer(ROOT, ed, PACK.name)).hexdigest()
                )
                self.assertEqual(info["celulas"], 83)
                self.assertEqual(info["buffers"], [0] * 16)
                self.assertEqual(
                    info["travessias"], [[i, i + 32] for i in range(18, 26)]
                )
                self.assertCountEqual(
                    info["bloqueios"], [[i, j] for i in (18, 25) for j in range(75, 80)]
                )
                for v in ("307", "308", "310"):
                    save = z.read(f"divisa-{v}.sav")
                    self.assertEqual(
                        sha256(save).hexdigest(), info["baterias"]["divisa-" + v]
                    )
                    self.assertEqual(z.read(f"canto-{v}.png"), z.read("canto-310.png"))
                    self.assertIn(f"continue-{v}.png", z.namelist())
                self.assertEqual(z.read("anterior.sav"), prev.read("retorno.sav"))
                self.assertEqual(
                    info["baterias"]["310"],
                    sha256(prev.read("retorno.sav")).hexdigest(),
                )
                current = z.read("retorno.sav")
                self.assertEqual(info["save"], sha256(current).hexdigest())
                old, new = slots(current)
                self.assertEqual(old, slots(prev.read("retorno.sav"))[1])
                self.assertEqual(old[1][PAYLOAD:][FLAGS], new[1][PAYLOAD:][FLAGS])
                self.assertEqual(
                    unpack_from("<HHBB", new[1], PAYLOAD), (23, 75, 96, 12)
                )
                for name in ("mata-menor", "mata-maior", "quina"):
                    self.assertIn(name + ".png", z.namelist())
