"""O jogador mantém o Surf no canto leste de Ever Grande e vê a mesma falésia."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from PIL import Image, ImageChops

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-coast04"
CAM = run_path(str(MOD / "camera.py"))
LAYER = run_path(str(MOD / "montar.py"))


class Coast(TestCase):
    def test_layer(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                data = rom_at_layer(ROOT, ed, MOD.name)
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

    def test_crossings(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed), ZipFile(
                ROOT / f"Aqui/apoio-surf-b/{ed}.zip"
            ) as z:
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
                        for p, q in zip(steps, steps[1:])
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
