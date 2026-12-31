"""As câmeras, as passagens e o Atlas precisam concordar nos dois cartuchos."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from, iter_unpack
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image

from gen1_4_downloads import rom_at_layer
from test_gen1_4_orla14 import index, ptr
from test_gen1_4_retornos_376 import verify_continue, verify_saved_routes

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-vistas-376"
BUILD = run_path(str(MOD / "montar.py"))
META = json.loads((MOD / "manifest.json").read_bytes())
Campaign, grid = BUILD["Campaign"], BUILD["grid"]


class Vistas(TestCase):
    def test_roms(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                verify_continue((ROOT / f"roms/Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes())
                data = rom_at_layer(ROOT, ed, MOD.name)
                base = BUILD["parent"](data, ed)
                self.assertEqual(sha256(base).hexdigest(), META[ed]["parent_sha256"])
                self.assertEqual(BUILD["install"](base, ed), data)
                old, game = Campaign(base), Campaign(data)
                before, after = index(old), index(game)
                view = after.pop(ptr(game, (94, 72)))
                self.assertEqual(before, after)
                self.assertEqual(len(before), 55)
                island, sea = grid(game, 637), grid(game, 1593)
                self.assertEqual(
                    [r[:-1] for r in sea], [r[:-1] for r in grid(old, 1593)]
                )
                self.assertTrue(all(r[-1] & 0xC00 for r in sea))
                self.assertEqual(
                    [r[-1] & 1023 for r in sea[9:]], [r[0] & 1023 for r in island[4:9]]
                )
                cells = {
                    (x, y): art[0]
                    for l, r, t, b, art in view
                    for x in range(l, r + 1)
                    for y in range(t, b + 1)
                }
                for y in range(9, 19):
                    for x in range(24, 30):
                        self.assertEqual(cells[x, y], island[y - 5][x - 23] & 1023)

                for lid in [1171, 1632]:
                    rows = grid(game, lid)
                    self.assertEqual([row[8:] for row in rows], grid(old, lid))
                    for y, row in enumerate(rows):
                        tile = 0x1643 if y in (0, len(rows) - 1) else 0x112B
                        self.assertEqual(row[:8], (tile,) * 8)
                for a, b, expected in [
                    ((90, 40), (90, 53), 1),
                    ((94, 95), (95, 11), -7),
                    ((95, 26), (95, 11), 17),
                ]:
                    for u, v, dist in ((a, b, expected), (b, a, -expected)):
                        self.assertEqual(
                            [
                                c["offset"]
                                for c in game.map(u)["connections"]
                                if c["map"] == game.ids[v]
                            ],
                            [dist],
                        )
                rebuilt = bytearray(base)
                BUILD["atlas"](rebuilt)
                for p in (0x4DF478, 0x6F8E10, 0x9ED8D4, 0xAA7DC4):
                    chunks = [
                        unpack_from("<HhhBB", data, p + i * 8) for i in range(532)
                    ]
                    for i, x in ((50, 769), (511, 1593)):
                        k, left, top, w, h = chunks[i]
                        self.assertEqual((left, w), (x, 16))
                        self.assertFalse(
                            any(
                                left < u + a
                                and u < left + w
                                and top < v + b
                                and v < top + h
                                for key, u, v, a, b in chunks
                                if key != k
                            )
                        )
                    self.assertEqual(data[p : p + 4256], rebuilt[p : p + 4256])
                for p in (0x6F83AC, 0xAA7360):
                    self.assertEqual(data[p : p + 1288], rebuilt[p : p + 1288])

    def test_proofs(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(
                ROOT / f"Aqui/vistas-376/{ed}.zip"
            ) as z:
                self.assertIsNone(z.testzip())
                verify_saved_routes(z.read)
                for batch, key in [
                    ("antes", "parent_sha256"),
                    ("depois", "rom_sha256"),
                ]:
                    report = json.loads(z.read(f"{batch}/resultado.json"))
                    self.assertEqual(report["rom"], META[ed][key])
                    frames = {name: pos for name, pos, _ in report["passos"]}

                    def shot(name):
                        return Image.open(
                            BytesIO(z.read(f"{batch}/{name}.png"))
                        ).convert("RGB")

                    # Descontar o passo de 16 px. O jogador e as ondas se movem.
                    a = shot("Seven-norte").crop((160, 16, 240, 144))
                    b = shot("Seven-sul").crop((160, 0, 240, 128))
                    self.assertEqual(a.tobytes() == b.tobytes(), batch == "depois")
                    for name in ("Rota12", "Birth"):
                        # Areia e madeira na faixa de Surf deixam pixels amarelos.
                        patch = shot(name + "-sul").crop((0, 24, 108, 78))
                        yellow = sum(
                            r > b + 35 and g > b + 20
                            for r, g, b in iter_unpack("3B", patch.tobytes())
                        )
                        self.assertEqual(yellow == 0, batch == "depois")
                    for name in ("Rota12", "Birth", "Seven"):
                        self.assertEqual(
                            frames[name + "-norte"], frames[name + "-volta"]
                        )
                        self.assertEqual(
                            frames[name + "-sul"], frames[name + "-continue"]
                        )
                        self.assertEqual(len(z.read(f"{batch}/{name}.sav")), 131072)
                        if batch == "depois":
                            self.assertEqual(
                                frames[name + "-migrado"], frames[name + "-sul"]
                            )
                            self.assertEqual(
                                frames[name + "-volta-migrado"], frames[name + "-norte"]
                            )
                self.assertEqual(frames["Birth-Sea509"], [96, 4, 16, 1])
                self.assertEqual(frames["Birth-Cave06"], [95, 26, 25, 0])
                checks = json.loads(z.read("estabilidade.json"))
                self.assertEqual(checks["rom"], META[ed]["rom_sha256"])
                for name in ("Sea040-Coast23", "Sea495-Coast01", "Sea472-Coast28"):
                    case = checks["cases"][name]
                    self.assertEqual(
                        (case["steps"], case["max_pending"], case["error"]),
                        (30, 0, None),
                    )
