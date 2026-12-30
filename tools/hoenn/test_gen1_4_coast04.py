"""O jogador mantém o Surf no canto leste de Ever Grande e vê a mesma falésia."""

import itertools
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-coast04"
CAM = run_path(str(MOD / "camera.py"))
LAYER = run_path(str(MOD / "montar.py"))


class Coast(TestCase):
    def test_layer(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                data = LAYER["install"](
                    rom_at_layer(ROOT, ed, "gen1-4-niveis-legado"), ed
                )
                source = LAYER["parent"](data, ed)
                self.assertEqual(LAYER["install"](source, ed), data)
                g = CAM["Campaign"](source)
                terrain = bytearray(source)
                for lid, w, points in (
                    (9, 40, [(39, y) for y in range(56, 69)] + [(38, 70)]),
                    (
                        1525,
                        8,
                        [(x, y) for y in range(1, 7) for x in range(7)]
                        + [(x, 7) for x in range(6)],
                    ),
                ):
                    pos = CAM["pointer"](source, g.layouts[lid] + 12)
                    for x, y in points:
                        i = pos + 2 * (w * y + x)
                        self.assertIn(unpack_from("<H", source, i)[0], (0x0170, 0x3170))
                        pack_into("<H", terrain, i, 0x1170)
                manifest = json.loads((MOD / "manifest.json").read_bytes())
                self.assertEqual(
                    sha256(terrain).hexdigest(), manifest[ed]["porymap_sha256"]
                )
                self.assertEqual(CAM["project"](bytes(terrain)), data)

    def test_cameras(self):
        from test_gen1_4_orla14 import index, ptr

        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                data = LAYER["install"](
                    rom_at_layer(ROOT, ed, "gen1-4-niveis-legado"), ed
                )
                old = CAM["Campaign"](LAYER["parent"](data, ed))
                game = CAM["Campaign"](data)
                before = index(old)
                current = index(game)
                self.assertEqual(len(before), 45)
                sea = ptr(game, (94, 12))
                self.assertNotIn(sea, before)
                bands = current.pop(sea)
                self.assertEqual(before, current)
                self.assertTrue(bands)
                self.assertTrue(
                    all(
                        -7 <= x <= u < 0 and -7 <= y <= v <= 1
                        for x, u, y, v, _ in bands
                    )
                )
                grid = game.layout(9)[1]
                expected = {}
                for y in range(-7, 2):
                    for x in range(-7, 0):
                        tile = (
                            unpack_from("<H", grid, 2 * ((69 + y) * 40 + 39 + x))[0]
                            & 1023
                        )
                        if tile != 0x170:
                            expected[x, y] = tile
                actual = {}
                for x, u, y, v, art in bands:
                    self.assertEqual(len(set(art)), 1)
                    for row in range(y, v + 1):
                        for col in range(x, u + 1):
                            self.assertNotIn((col, row), actual)
                            actual[col, row] = art[0]
                self.assertEqual(actual, expected)

    def test_evidence(self):
        checks = run_path(str(ROOT / "Aqui/apoio-surf-b/conferir.py"))
        logs = checks["main"]()
        corner = logs["quinas/Sea473.json"]
        self.assertEqual([r[4:6] for r in corner[:3]], [[1, 0]] * 3)
        self.assertEqual({r[1] for r in corner}, {"Scene075", "Sea473", "Coast14"})
        for d, dest, count in (("L", "Sea405", 6), ("O", "EverGrandeCity", 7)):
            for y in range(1, count + 1):
                trip = logs[f"quinas/Coast04-{d}-{y}.json"]
                self.assertEqual([r[1] for r in trip], ["Coast04", dest, "Coast04"])
                self.assertEqual(trip[0][4:6], [7 if d == "L" else 0, y])

    def test_current(self):
        import sys
        from unittest.mock import patch

        from test_gen1_4_orla14 import index

        dest = MOD.parent / "gen1-4-curvas-surf"
        build = run_path(str(dest / "montar.py"))
        evidence = ROOT / "Aqui/apoio-surf-b"
        with patch.object(sys, "path", [str(evidence), *sys.path]):
            replay = run_path(str(evidence / "curvas.py"))
        logs = []
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                data = rom_at_layer(ROOT, ed, dest.name)
                before = rom_at_layer(ROOT, ed, "gen1-4-quarto-golpe")
                self.assertEqual(build["parent"](data, ed), before)
                self.assertEqual(build["install"](before, ed), data)
                original = CAM["Campaign"](before)
                terrain = bytearray(before)
                for lid, count in ((9, 14), (1525, 48), (7, 5), (43, 5)):
                    delta = json.loads((dest / f"J{lid}.json").read_bytes())
                    self.assertEqual(delta["roms"][ed], sha256(before).hexdigest())
                    addr = original.layouts[lid]
                    w = unpack_from("<I", before, addr)[0]
                    base = CAM["pointer"](before, addr + 12)
                    self.assertEqual(len(delta["alteracoes"]), count)
                    for cell in delta["alteracoes"]:
                        where = base + 2 * (cell["x"] + cell["y"] * w)
                        self.assertEqual(
                            unpack_from("<H", terrain, where)[0], cell["antes"]
                        )
                        if lid in (7, 43):
                            self.assertEqual(
                                (cell["antes"] ^ cell["depois"]) & 0xFC00, 0
                            )
                        else:
                            self.assertEqual(cell["depois"], 0x1170)
                        pack_into("<H", terrain, where, cell["depois"])
                self.assertEqual(build["project"](CAM["project"](bytes(terrain))), data)
                now = CAM["Campaign"](data)
                current = index(now)
                self.assertEqual(len(current), 53)
                self.assertEqual(
                    {a: current[a] for a in index(original)}, index(original)
                )
                with ZipFile(evidence / f"Curvas-{ed}.zip") as z:
                    with TemporaryDirectory() as tmp:
                        rom = Path(tmp) / "local.gba"
                        rom.write_bytes(data)
                        logs.append(replay["audit"](z, ed, replay["Atlas"](rom)))

                    def frame(path, crop):
                        with Image.open(BytesIO(z.read(path + ".png"))) as image:
                            return image.crop(crop)

                    for title, xy, offset in [
                        ("atlas/Sea334-N-Coast10", (0, 0, 80, 64), (0, 16)),
                        ("atlas/Sea417-N-Sea412", (0, 24, 80, 104), (0, 16)),
                    ]:
                        x, y, u, v = xy
                        dx, dy = offset
                        first = frame(title + "-0", xy)
                        second = frame(title + "-1", (x + dx, y + dy, u + dx, v + dy))

                        # A onda muda de fase durante o passo. Comparar a silhueta e
                        # as cores das pedras, inclusive as pontas cercadas de água.
                        def stone(image):
                            return {
                                (x, y): rgb
                                for (x, y) in itertools.product(
                                    range(image.width), range(image.height)
                                )
                                if (rgb := image.getpixel((x, y)))[0] > rgb[2]
                            }

                        self.assertGreater(len(stone(first)), 1300)
                        self.assertEqual(stone(first), stone(second), title)
                    self.assertIsNone(
                        ImageChops.difference(
                            frame("ever/depois-aproximacao", (32, 0, 90, 64)),
                            frame("ever/depois-quina", (32, 16, 90, 80)),
                        ).getbbox()
                    )
        self.assertEqual(logs[0], logs[1])

    def test_crossings(self):
        for ed in ("Normal", "Hard"):
            with (
                self.subTest(ed=ed),
                ZipFile(ROOT / f"Aqui/apoio-surf-b/{ed}.zip") as z,
            ):
                old = json.loads(z.read("ever/antes.json"))
                fixed = json.loads(z.read("ever/depois.json"))
                manifest = json.loads((MOD / "manifest.json").read_bytes())[ed]
                self.assertEqual(old["rom"], manifest["parent_sha256"])
                self.assertEqual(fixed["rom"], manifest["rom_sha256"])
                self.assertEqual(
                    sha256(z.read("ever/quina.sav")).hexdigest(),
                    fixed["baterias"]["quina.sav"],
                )
                self.assertEqual(
                    [r[6] for r in old["passos"]], [True, False, True, False]
                )
                steps = fixed["passos"]
                self.assertTrue(all(r[6] for r in steps))
                self.assertEqual(
                    {(r[4], r[5]) for r in steps if r[1] == "Coast04"},
                    {(x, y) for x in range(8) for y in range(1, 7)}
                    | {(x, 7) for x in range(6)},
                )
                for a, b in (("Sea412", "Coast04"), ("Coast04", "Sea412")):
                    pairs = [
                        (p[4], q[4])
                        for p, q in itertools.pairwise(steps)
                        if (p[1], q[1]) == (a, b)
                    ]
                    self.assertEqual({min(x, y) for x, y in pairs}, set(range(6)))

                def cliff(name, offset):
                    # Omitir a vegetação animada. O deslocamento de um passo é de 16 pixels.
                    with Image.open(BytesIO(z.read(f"ever/{name}.png"))) as im:
                        return im.crop((32, offset, 90, offset + 64))

                expected = cliff("depois-quina", 16)
                self.assertIsNotNone(
                    ImageChops.difference(
                        cliff("antes-aproximacao", 0), expected
                    ).getbbox()
                )
                for view in ("depois-aproximacao", "depois-retorno"):
                    self.assertIsNone(
                        ImageChops.difference(cliff(view, 0), expected).getbbox()
                    )


if __name__ == "__main__":
    main()
