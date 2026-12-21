"""A mesma missão fecha 23 portas e a escada do Oak nas duas edições."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
import unittest
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-eventos-obrigatorios"
layer = run_path(str(MOD / "montar.py"))


class Eventos(unittest.TestCase):
    def test_entradas_e_etapas(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = layer["parent"](rom, ed)
                self.assertEqual(layer["install"](base, ed), rom)
                game = layer["Campaign"](rom)
                pointer = layer["pointer"]

                def actors(m, match):
                    e = pointer(rom, game.headers[divmod(m, 256)]+4)
                    p = pointer(rom, e+4)
                    return [unpack_from("<hh", rom, obj+4)
                            for obj in range(p, p+24*rom[e], 24) if match(obj)]

                def guide(obj):
                    return pointer(rom, obj+16) == layer["GUIDE"] if rom[obj+19] else False

                def rival(obj):
                    return rom[obj+1:obj+3] == b"\xfd\x3e"

                self.assertEqual(len(layer["GYMS"]), 24)
                for _, _, inner, m, _, _, xy in layer["GYMS"]:
                    self.assertEqual(actors(m, guide), [xy], hex(m))
                    target = game.map(divmod(inner, 256))["id"]
                    doors = game.map(divmod(m, 256))["warp_events"]
                    self.assertIn(xy, [(d["x"], d["y"]) for d in doors if d["dest_map"] == target])
                for _, m, *_ in layer["SITES"]:
                    self.assertFalse(actors(m, rival))
                for m, x, y in layer["STOPS"]:
                    self.assertEqual(actors(m, rival), [(x, y)])
                self.assertEqual(unpack_from("<4H", rom, 0x4eb708), (0x252c, 13, 0x2512, 0x2504))
                with ZipFile(ROOT / f"Aqui/eventos-obrigatorios/{ed}.zip") as z:
                    log = json.loads(z.read("controle.json"))
                self.assertEqual(log["depois"], sha256(rom).hexdigest())
                self.assertEqual(log["antes"], sha256(base).hexdigest())
                self.assertEqual(log["vitoria"], [1, 0x6d41])
                for name, hint in (("eren", 25), ("guia-dewford", 33), ("guia-carvalho", 33),
                                   ("guia-ciclismo", 37), ("guia-cerulean", 38), ("patrulha", 66),
                                   ("navio", 51), ("porygon", 58)):
                    self.assertEqual(log[name][2:4], [hint, False])
                self.assertEqual(log["entrada"][0], [87, 0])
                self.assertEqual(log["final-livre"][4], [])


if __name__ == "__main__":
    unittest.main()
