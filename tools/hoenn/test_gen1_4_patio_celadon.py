"""Grade, rocha sobre areia e retomada dos três pontos das fotos."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from build_gen1_4_good_rod import map_header, pointer
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-patio-celadon"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/patio-celadon"
M = run_path(str(PACK / "montar.py"))
EDITIONS = ("Normal", "Hard")


def grid(data, key):
    layout = pointer(data, map_header(data, key))
    w, h = unpack_from("<II", data, layout)
    first = pointer(data, layout + 12)
    return [list(unpack_from(f"<{w}H", data, first + y * w * 2)) for y in range(h)]


class Patio(TestCase):
    def test_only_requested_cells(self):
        for ed in EDITIONS:
            data = rom_at_layer(ROOT, ed, PACK.name)
            old = M["parent"](data, ed)
            self.assertEqual(old, rom_at_layer(ROOT, ed, "gen1-4-margens"))
            self.assertEqual(data, M["install"](old, ed))
            city = grid(old, 0x2506)
            city[32][44:49] = [0x3176, 0x319D, 0x316E, 0x319E, 0x3176]
            self.assertEqual(grid(data, 0x2506), city)
            port = grid(old, 0x6009)
            port[1][13:16] = [0x3195, 0x316E, 0x3196]
            for x in (6, 30):
                port[12][x : x + 2] = [0x36A2, 0x36A3]
                port[13][x : x + 2] = [0x36A4, 0x36A5]
            self.assertEqual(grid(data, 0x6009), port)

    def test_dry_boulders(self):
        for ed in EDITIONS:
            data = rom_at_layer(ROOT, ed, PACK.name)
            layout = pointer(data, map_header(data, 0x6009))
            main, bank = (pointer(data, layout + i) for i in (16, 20))

            def read(addr, idx):
                tiles = pointer(data, addr + 12) + 16 * idx
                attrs = pointer(data, addr + 16) + 4 * idx
                return list(unpack_from("<8H", data, tiles)), data[attrs : attrs + 4]

            for i, donor in enumerate([0x1CB, 0x1CC, 0x1D3, 0x1D4]):
                base, behavior = read(main, 0x1D6 if i < 2 else 0x11D)
                rock, _ = read(main, donor)
                base[7 - i] = rock[7 - i]
                self.assertEqual(read(bank, 34 + i), (base, behavior))
            old = M["parent"](data, ed)
            self.assertEqual(data[0x9E8640:0x9E86C8], old[0x9E8380:0x9E8408])
            self.assertEqual(data[0x9E8440:0x9E8640], old[0x9E8440:0x9E8640])

    def test_mgba(self):
        with ZipFile(PROOF / "mgba.zip") as z:
            for ed in EDITIONS:
                log = json.loads(z.read(f"{ed}/prova.json"))
                meta = json.loads((PACK / "manifest.json").read_bytes())[ed]
                self.assertEqual(log["rom"], meta["rom_sha256"])
                self.assertEqual(log["origem"], meta["parent_sha256"])
                cases = log["casos"]
                self.assertEqual(cases["patio"]["inicio"], [0x2506, 44, 33, 1])
                self.assertIn(["D", 0x6009, 14, 3, 1], cases["patio"]["passos"])
                self.assertIn(["U", 0x2506, 46, 39, 1], cases["patio"]["passos"])
                for name, x, ys in (("oeste", 8, (13, 12)), ("leste", 29, (12, 13))):
                    self.assertEqual(
                        cases[name]["bloqueios"], [[0x6009, x, y, 1] for y in ys]
                    )
                    self.assertIn(["D", 0x6009, x, 15, 1], cases[name]["passos"])
                for name, case in cases.items():
                    self.assertEqual(case["inicio"], case["volta"])
                    s = name + "-continue"
                    self.assertEqual(
                        sha256(z.read(f"{ed}/{s}.sav")).hexdigest(), case["saves"][s]
                    )
                    for pic, digest in case["telas"].items():
                        self.assertEqual(
                            sha256(z.read(f"{ed}/{pic}.png")).hexdigest(), digest
                        )
