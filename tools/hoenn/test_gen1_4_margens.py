"""Conferir as células físicas, o Continue e a conexão preservada do porto."""
from collections import Counter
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
PACK = ROOT / "mods/hoenn/gen1-4-margens"
PROOF = ROOT / "Aqui/ia6-kanto/margens"
M = run_path(str(PACK / "montar.py"))


def grid(rom, key):
    g, n = map(int, key.split("."))
    layout = pointer(rom, map_header(rom, (g << 8) | n))
    w, h = unpack_from("<II", rom, layout)
    return w, h, pointer(rom, layout + 12)


class Margens(TestCase):
    def test_rebuild_and_cells(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            previous = M["parent"](rom, ed)
            self.assertEqual(M["install"](previous, ed), rom)
            for addr, data in zip((0x4e7920, 0x4eca40), M["tables"]()):
                self.assertEqual(rom[addr:addr+len(data)], data)

            changed = Counter()
            windows = 0
            for row in (PACK / "grade.tsv").read_text().splitlines()[1:]:
                key, sx, sy, old, new = row.split()
                x, y = int(sx), int(sy)
                w, h, _ = grid(rom, key)
                if not (0 <= x < w and 0 <= y < h):
                    windows += 1
                    continue
                changed[key] += 1
                for source, block in [(previous, old), (rom, new)]:
                    _, _, start = grid(source, key)
                    value, = unpack_from("<H", source, start + 2*(w*y+x))
                    self.assertEqual(value, int(block, 16), (ed, row))
            self.assertEqual(changed, {"96.7":37, "0.30":43, "0.3":147,
                                       "37.0":30, "37.3":3, "76.17":41, "93.9":44})
            self.assertEqual(windows, 106)

    def test_continue_and_west_atlas(self):
        call = run_path(str(PACK / "hooks.py"))["call"]
        read = run_path(str(ROOT / "tools/porymap/atlas_journey.py"))["read"]
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            base = M["parent"](rom, ed)
            self.assertEqual(base, rom_at_layer(ROOT, ed, "gen1-4-atlas-oeste"))
            self.assertEqual(base[0x151292:0x151296], call(0x46E030))
            self.assertEqual(rom[0x151292:0x151296], call(0x4EF900))
            # Os dois saltos Thumb seguem para o Atlas e depois para Celadon.
            self.assertEqual(unpack_from("<I", rom, 0x4EF920)[0], 0x0846E031)
            self.assertEqual(unpack_from("<I", rom, 0x46E048)[0], 0x084E6C01)
            self.assertEqual(rom[0x46E000:0x46E8C0], base[0x46E000:0x46E8C0])
            self.assertEqual(rom[0x17AF96:0x17AF9A], base[0x17AF96:0x17AF9A])
            for scale in (1, 2):
                self.assertEqual(read(rom, scale), read(base, scale))

    def test_mgba(self):
        with ZipFile(PROOF / "provas.zip") as z:
            for ed in ("Normal", "Hard"):
                def read(name):
                    return json.loads(z.read(f"{ed}/{name}.json"))

                cases = [f for f in z.namelist() if f.startswith(ed + "/campo/") and f.endswith(".json")]
                self.assertEqual(len(cases), 14)
                for f in cases:
                    case = json.loads(z.read(f))
                    self.assertTrue(case["continue_novo"])
                    self.assertEqual(case["continue_antigo"], case["volta"])
                    self.assertNotEqual(case["ida"], case["volta"])
                self.assertEqual(read("campo/foz")["continue_antigo"], [34, 25])
                self.assertEqual(read("campo/divisa")["volta"], [19, 5])
                self.assertEqual(read("campo/cerulean")["ida"], [37, 20])
                paths = read("trajetos/trajetos")
                self.assertEqual(paths["vermilion"]["passos"][1:3], [[1, 8], [1, 8]])
                self.assertEqual(paths["foz-canal"]["passos"], [[96, 8, 5, 0], [96, 7, 21, 31]])
                self.assertEqual(paths["flores"]["passos"][5], [23, 27])
                trip = read("canal/viagem")
                rom = rom_at_layer(ROOT, ed, PACK.name)
                self.assertEqual(trip["rom"], sha256(rom).hexdigest())
                self.assertEqual(len(trip["passos"]), 357)
                self.assertEqual(len(trip["duelos"]), 4)
                self.assertEqual(len(trip["saves"]), 5)
                self.assertEqual(trip["balsas"], [[0x4C29, 0x600A], [0x4C3B, 0x600A], [0x4C33, 0x600A]])
