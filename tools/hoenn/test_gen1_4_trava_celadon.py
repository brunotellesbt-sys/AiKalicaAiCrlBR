"""Verificar a travessia e o recorte do cais nas duas edições."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-trava-celadon"
build = run_path(str(MOD / "montar.py"))
from campanha import Campaign, pointer


class CeladonVermilion(TestCase):
    def test_canal_e_cais(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, MOD.name)
            base = build["parent"](rom, ed)
            self.assertEqual(build["install"](base, ed), rom)
            expected = bytearray(base)
            game = Campaign(base)
            build["celadon"](expected, game)
            build["camera"](expected)
            pos = pointer(base, game.layouts[486] + 12)
            # Repetir o desenho de y=37 sem abrir espaço de Surf ou mudar o warp.
            for y in (38, 39):
                for x in range(21, 26):
                    off = pos + 2 * (48 * y + x)
                    self.assertEqual(unpack_from("<H", base, off)[0], 0x152B)
                    source = pos + 2 * (48 * 37 + x)
                    value = unpack_from("<H", base, source)[0] | 0x400
                    expected[off : off + 2] = value.to_bytes(2, "little")
            self.assertEqual(sha256(rom).digest(), sha256(expected).digest())
            with ZipFile(MOD / "provas" / f"{ed}.zip") as proof:
                data = json.loads(proof.read("campo.json"))
                self.assertEqual(data["antes"], sha256(base).hexdigest())
                self.assertEqual(data["depois"], sha256(rom).hexdigest())
                self.assertEqual(data["falha"]["copias"], [1, 2, 3, 4, 5])
                self.assertEqual(
                    data["travessias"], [[37, 6, 46, 39, 0], [96, 9, 14, 0, 0]] * 6
                )
                self.assertEqual(data["depois-retorno"], [35, 4, 32, 5])
                for town in ("celadon", "vermilion"):
                    for version in ("antigo", "novo"):
                        key = f"{town}-{version}"
                        self.assertEqual(
                            data[key], sha256(proof.read(key + ".sav")).hexdigest()
                        )
