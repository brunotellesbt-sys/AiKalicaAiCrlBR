"""Confere o museu, a origem selvagem e a Flash das duas edições do #398."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PROOF, ROOT, slots
from test_gen1_4_evolucoes_385 import verify_flash

LAYER = "gen1-4-fosseis-hisui"
BUILD = run_path(str(ROOT / "mods/hoenn" / LAYER / "montar.py"))
ARCHIVE = ROOT / "Aqui/fosseis-hisui"
HISUI = {993, 994, 995, 996, 998, 999, 903, 904}


class Hisui(TestCase):
    def test_release(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                base = rom_at_layer(ROOT, ed, "gen1-4-familias-385")
                rom = rom_at_layer(ROOT, ed, LAYER)
                self.assertTrue(BUILD["patch"](base) == rom)
                self.assertTrue(BUILD["install"](base, ed) == rom)
                self.assertTrue(BUILD["parent"](rom, ed) == base)
                with self.assertRaises(ValueError):
                    BUILD["patch"](rom)
                start = BUILD["ITEMS"]
                changed = set()
                for item in range(876):
                    pos = start + item * 48
                    if base[pos:pos+48] != rom[pos:pos+48]:
                        changed.add(item)
                        self.assertEqual(base[pos:pos+48], bytes(48))
                        self.assertEqual(rom[pos+30] >> 3, 0)
                self.assertEqual(changed, {686, 687, 688, 689})
                recipes = unpack_from("<I", rom, 0x174910)[0] + 52 - 0x08000000
                self.assertEqual(rom[recipes:recipes+120], base[0x8A9D44:0x8A9DBC])
                for i, species in enumerate((993, 995, 998, 999)):
                    self.assertEqual(unpack_from("<HHI", rom, recipes+120+8*i), (species, 686+i, 0))

    def test_encounters(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER)
                for key in range(1, 494):
                    pos = BUILD["STAGES"] + 56 * key
                    self.assertFalse(HISUI.intersection(unpack_from("<24H", rom, pos + 6)), key)
                h = json.loads((ARCHIVE / f"habitats-{ed}.json").read_bytes())
                self.assertEqual(h["rom"], sha256(rom).hexdigest())
                self.assertEqual(len(h["routes"]), 108)
                self.assertEqual({phase for _, _, phase, _ in h["draws"]}, {0, 1, 2})
                drawn = {int(s) for _, _, _, counts in h["draws"] for s in counts}
                self.assertTrue({58, 100, 211, 215} <= drawn)
                self.assertFalse(drawn & HISUI)

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, LAYER)
            with ZipFile(PROOF / f"{ed}.zip") as z:
                seed = z.read("prisao/dezoito.sav")
            with ZipFile(ARCHIVE / f"{ed}.zip") as z:
                self.assertIsNone(z.testzip())
                for case in ("museu", "seafoam", "estoque"):
                    with self.subTest(edition=ed, case=case):
                        log = json.loads(z.read(f"{case}/resultado.json"))
                        raw = z.read(f"{case}/final.sav")
                        self.assertEqual(log["origem"], sha256(seed).hexdigest())
                        self.assertEqual(log["rom"], sha256(rom).hexdigest())
                        self.assertEqual(log["save"]["save_sha256"], sha256(raw).hexdigest())
                        self.assertEqual(log["depois"], log["retorno"])
                        verify_flash(raw, slots(seed)[1], rom, log["retorno"])
                        if case == "museu":
                            bag = [[i, 1] for i in (165, 169, 170, 686, 687, 688, 689)]
                            self.assertEqual(log["antes"]["mochila"], bag)
                            self.assertEqual(len(log["usos"]), 5)
                            team = [260]
                            for step, item, species in zip(log["usos"], (689, 688, 687, 686, 165),
                                                           (999, 998, 995, 993, 138)):
                                bag.remove([item, 1])
                                team.append(species)
                                self.assertEqual(step["mochila"], bag)
                                self.assertEqual([m["especie"] for m in step["equipe"]], team)
                            self.assertEqual(log["retorno"]["equipe"], step["equipe"])
                        elif case == "seafoam":
                            self.assertEqual(log["encontro"]["especie"], 215)
                            self.assertEqual(log["retorno"]["equipe"][1]["especie"], 215)
                        else:
                            self.assertEqual(log["retorno"]["mochila"], [[i, 999] for i in range(686, 690)])


if __name__ == "__main__":
    main()
