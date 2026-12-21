"""O Fly de Circuit Town usa o ponto da B2 e o retorno do Centro do #342."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-circuit-fly"
layer = run_path(str(MOD / "montar.py"))


class CircuitFly(TestCase):
    def test_downloads_and_flights(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(MOD / "provas" / f"{ed}.zip") as archive:
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = layer["parent"](rom, ed)
                self.assertEqual(layer["install"](base, ed), rom)
                self.assertEqual(len(rom), 32 * 1024 * 1024)
                table = unpack_from("<I", rom, 0x15FD78)[0] - 0x08000000
                self.assertEqual(unpack_from("<BBHH", rom, table + 42 * 8), (96, 98, 14, 11))
                self.assertEqual(unpack_from("<HHBB", rom, 0x4E24C8 + 1224 * 12), (0x3E00, 125, 83, 6))
                # O Fly continua distinguindo os pontos 107 e 1224 na seção 125.
                self.assertEqual(rom[0x4E24C8:0x4E5E34], base[0x4E24C8:0x4E5E34])
                report = json.loads(archive.read("campo.json"))
                for case, result in report.items():
                    source = base if case == "antes" else rom
                    self.assertEqual(result["sha256"], sha256(source).hexdigest())
                for case in ("antes", "sem-visita"):
                    self.assertEqual(report[case]["cursor"], [68, 83, 6])
                flight = report["depois"]
                self.assertEqual(flight["divisa-depois"], [37, 44, 43, 8, True, True])
                self.assertEqual(flight["cursor"], [1224, 83, 6])
                self.assertEqual(flight["pouso"], [96, 98, 14, 11, True, True])
                self.assertEqual(flight["passo"], [96, 98, 14, 12, True, True])
                self.assertEqual(report["balsa"]["pallet"][4], False)
                self.assertEqual(report["balsa"]["terminal"], [76, 48, 16, 13, True, True])
