"""Protege a montagem, a compra da Prism Scale e as comparações do #396."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from locais_385 import CASES
from test_gen1_4_condicoes_385 import LOCAL_ARCHIVE, verify_case, verify_location
from test_gen1_4_estabilidade_c import ROOT, PROOF, slots
from test_gen1_4_evolucoes_385 import LAYER, SPECIES_INFO, verify_flash

CURRENT = "gen1-4-pedras-385"
BUILD = run_path(str(ROOT / "mods/hoenn" / CURRENT / "montar.py"))


class Pedras(TestCase):
    def test_rebuild_and_restore(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                base = rom_at_layer(ROOT, ed, LAYER)
                rom = rom_at_layer(ROOT, ed, CURRENT)
                self.assertTrue(BUILD["patch"](base) == rom)
                self.assertTrue(BUILD["install"](base, ed) == rom)
                self.assertTrue(BUILD["parent"](rom, ed) == base)
                # Só podem mudar as quatro últimas entradas de Eevee e as duas de Feebas.
                restored = bytearray(rom)
                for species, start, end in [(133, 6, 10), (349, 0, 2)]:
                    addr, = unpack_from("<I", base, SPECIES_INFO + species * 260 + 160)
                    rows = slice(addr - 0x08000000 + 12*start, addr - 0x08000000 + 12*end)
                    self.assertNotEqual(base[rows], rom[rows])
                    restored[rows] = base[rows]
                self.assertTrue(restored == base)
                with self.assertRaises(ValueError):
                    BUILD["patch"](rom)

    def evidence(self, ed, batch, name, rom):
        with ZipFile(PROOF / f"{ed}.zip") as z:
            seed = z.read("prisao/dezoito.sav")
        with ZipFile(LOCAL_ARCHIVE / f"{batch}-{ed}.zip") as z:
            log = json.loads(z.read(f"{name}/resultado.json"))
            raw = z.read(f"{name}/final.sav")
            self.assertEqual((log["edicao"], log["caso"]), (ed, name))
            self.assertEqual(log["origem"], sha256(seed).hexdigest())
            self.assertEqual(log["rom"], sha256(rom).hexdigest())
            self.assertEqual(log["save"]["save_sha256"], sha256(raw).hexdigest())
            verify_flash(raw, slots(seed)[1], rom, log["retorno"])
            return log, raw

    def test_previous_methods(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, LAYER)
            for name, old in [("bosque-dia-159", 470), ("gelo-noite-159", 471), ("feebas-beleza", 350)]:
                with self.subTest(edition=ed, case=name):
                    case, site = CASES[name]
                    log, raw = self.evidence(ed, "base", name, rom)
                    verify_case(case._replace(target=old), log)
                    if site:
                        verify_location(site, log, raw)

    def test_pewter(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, CURRENT)
                log, _ = self.evidence(ed, "pewter", "pewter", rom)
                shop = log["vendedor"]
                self.assertEqual((shop["grupo_numero"], shop["xy"]), ([40, 5], [4, 6]))
                self.assertEqual(log["save"]["grupo_numero"], [40, 5])
                self.assertEqual(log["saldo"][0] - log["saldo"][1], 3000)
                # O vendedor também entrega o item-chave 703 na primeira interação.
                step, = log["usos"]
                self.assertTrue(step["animacao"])
                self.assertEqual(log["retorno"], log["depois"])
                self.assertEqual(log["retorno"], {k: step[k] for k in ("equipe", "mochila")})
                for key, species, level, held, bag in [
                    ("antes", 349, 29, 0, [1, 102]),
                    ("compra", 349, 29, 0, [1, 102, 234, 703]),
                    ("equipada", 349, 29, 234, [1, 102, 703]),
                    ("retorno", 350, 30, 0, [1, 703]),
                ]:
                    mon, = log[key]["equipe"]
                    self.assertEqual(mon["pid"], log["antes"]["equipe"][0]["pid"])
                    self.assertEqual((mon["especie"], mon["nivel"], mon["item"]), (species, level, held))
                    self.assertEqual(log[key]["mochila"], [[item, 1] for item in bag])


if __name__ == "__main__":
    main()
