"""Piso, passagem livre e retomada das baterias de Pallet em ambas as edições."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack, pack_into, unpack_from
from unittest import TestCase

from build_gen1_4_good_rod import map_header, pointer
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-pallet-lago"
PROOF = ROOT / "Aqui/ia6-kanto/pallet-lago"
M = run_path(str(PACK / "montar.py"))


class Pallet(TestCase):
    def test_only_pallet_and_continue(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            self.assertEqual(M["install"](base, ed), rom)
            layout = pointer(base, map_header(base, 0x2500))
            self.assertEqual(unpack_from("<II", base, layout), (26, 30))
            start = pointer(base, layout + 12)

            def at(x, y):
                return start + (26*y+x)*2

            def block(x, y):
                return unpack_from("<H", rom, at(x, y))[0]

            expected = bytearray(base)
            edits = M["CELLS"]
            self.assertEqual(len({(x, y) for x, y, _, _ in edits}), 44)
            for x, y, before, after in edits:
                self.assertEqual(unpack_from("<H", expected, at(x, y))[0], before)
                pack_into("<H", expected, at(x, y), after)
            code = rom[M["START"]:M["LIMIT"]]
            self.assertIn(b"".join(pack("<bbHH", *cell) for cell in edits), code)
            expected[M["START"]:M["LIMIT"]] = code
            self.assertEqual(sha256(expected).digest(), sha256(rom).digest())
            self.assertEqual(block(18, 25), 0x32da)
            self.assertEqual(block(18, 25), block(18, 24))
            self.assertEqual([block(x, 29) for x in range(18, 26)], [0x40e, 0x40f]*4)
            for x in range(11, 26):
                for y in range(25, 29):
                    self.assertIn(block(x, y), (0x3001, 0x3004, 0x32da))
            for y in range(17, 26):
                self.assertEqual(block(22, y), 0x3001)
            for y in range(25, 30):
                self.assertEqual(block(10, y), 0x112c)
                self.assertEqual(block(9, y), 0x112b)

    def test_gameplay(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed
            data = json.loads((folder / "prova.json").read_bytes())
            rom = rom_at_layer(ROOT, ed, PACK.name)
            self.assertEqual(data["rom"], sha256(rom).hexdigest())
            self.assertEqual(data["origem"], sha256(M["parent"](rom, ed)).hexdigest())
            self.assertEqual(data["pixels_diferentes_antes_apos"][1], 0)
            for name in ("sul", "lago", "leste", "tablado", "direita", "esquerda", "fundo", "ponta", "cerca"):
                for key in ("bateria_antiga", "bateria_nova"):
                    self.assertEqual(len(bytes.fromhex(data[name][key])), 32)
                for suffix in ("-antes", ""):
                    self.assertTrue((folder / f"{name}{suffix}.png").is_file())
            for name in ("tablado", "direita", "esquerda", "fundo", "ponta"):
                self.assertEqual(data[name]["surf"], [True, False])
            for name in ("margem", "piso", "gramado", "lateral", "lado", "acesso", "canal"):
                self.assertEqual(data[name]["surf"], name == "canal")
                self.assertEqual(data[name]["passos"][-1], data[name]["origem"])
            self.assertEqual(data["madeira"]["terra"], [11, 24])
            self.assertEqual(data["desembarque"]["terra"], [11, 25])
            for name in ("porto", "rota21"):
                self.assertEqual(data[name], "ida e volta")

    def test_canal_encounter(self):
        for ed in ("Normal", "Hard"):
            folder = PROOF / ed / "pelipper"
            data = json.loads((folder / "viagem.json").read_bytes())
            rom = rom_at_layer(ROOT, ed, PACK.name)
            self.assertEqual(data["rom"], sha256(rom).hexdigest())
            self.assertEqual((data["mapa"], data["agua"], data["especie"]), (0x2500, 1, 279))
            steps = data["passos"]
            self.assertEqual(steps[0], ["U", 0x2500, 10, 29, 8])
            self.assertEqual(steps[-1], ["D", 0x2527, 10, 0, 8])
            self.assertEqual(steps[data["ida"] - 1][2:4], data["batalha"])
            self.assertEqual({tuple(p[1:]) for p in steps[:-1]},
                             {(0x2500, 10, y, 8) for y in range(23, 30)})
            self.assertEqual(len(data["imagens"]), 7)
            for tag, digest in data["imagens"].items():
                self.assertEqual(sha256((folder / (tag + ".png")).read_bytes()).hexdigest(), digest)
