"""Patches, interiores exclusivos, retornos e provas da residência de Cinnabar."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
LAYER = "gen1-4-mansao"
M = run_path(str(ROOT/"mods/hoenn"/LAYER/"montar.py"))
TOWN, FLOORS = M["TOWN"], M["FLOORS"]


class Mansao(TestCase):
    def test_pair(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, LAYER)
                old = M["parent"](rom, ed)
                self.assertEqual(M["install"](old, ed), rom)
                src, game = M["Campaign"](old), M["Campaign"](rom)
                self.assertEqual(set(game.headers)-set(src.headers), set(FLOORS))
                self.assertEqual(set(game.layouts)-set(src.layouts), set(M["LAYOUTS"]))
                self.check_street(src, game)
                self.check_residence(src, game)
                self.check_proof(ed, old, rom)

    def check_street(self, src, game):
        grid = M["grid"]
        before, after = grid(src, TOWN), grid(game, TOWN)
        self.assertEqual(after, M["street"](before))
        for y in range(3):
            self.assertEqual(after[y+13][17:21], before[y+8][17:21])
        self.assertEqual(after[16][18:20], before[11][18:20])
        # Fundo do piso do lado de fora, frente e atributos da loja original.
        # Comparar dados reais da ROM, independentemente do gerador de plantas.
        ptr = M["pointer"]
        lid = game.layouts[489]
        primary, secondary = (ptr(game.data, lid + i) for i in (16, 20))
        blocks = ptr(game.data, primary + 12)
        sand = blocks + (after[17][19] & 1023) * 16
        self.assertEqual(after[17][19], 0x30D9)
        for x in (17, 20):
            original = before[11][x] & 1023
            corner = (after[16][x] & 1023) - 640
            self.assertGreaterEqual(corner, 0)
            self.assertEqual(after[16][x] >> 10, before[11][x] >> 10)
            old = blocks + 16 * original
            new = ptr(game.data, secondary + 12) + 16 * corner
            self.assertEqual(game.data[new:new+8], game.data[sand:sand+8])
            self.assertEqual(game.data[new+8:new+16], src.data[old+8:old+16])
            self.assertEqual(game.data[old:old+16], src.data[old:old+16])
            old_attr = ptr(src.data, primary + 16) + 4 * original
            attr = ptr(game.data, secondary + 16) + 4 * corner
            self.assertEqual(game.data[attr:attr+4], src.data[old_attr:old_attr+4])
        for y in range(15, 20):
            self.assertEqual(after[y][:15], before[y][:15], "área do barco")
        for x in range(17, 22):
            self.assertEqual(after[7][x] >> 10, 12, "passagem por trás do telhado")
        town = game.map(TOWN)
        self.assertEqual(town["connections"], src.map(TOWN)["connections"])
        old = src.map(TOWN)["warp_events"]
        old[4].update(x=19, y=16)
        self.assertEqual(town["warp_events"][:-1], old)
        self.assertEqual(game.map((46, 7)), src.map((46, 7)))
        self.assertTrue(all(int(w["dest_warp_id"]) == 4
                            for w in game.map((46, 7))["warp_events"]))
        self.assertEqual(town["warp_events"][7], dict(
            x=19, y=11, elevation=0, dest_map=game.ids[FLOORS[0]], dest_warp_id="1"))

    def check_residence(self, src, game):
        family = (96, 110)
        self.assertEqual(game.map(family)["object_events"],
                         src.map(family)["object_events"][:4])
        self.assertEqual(game.map(family)["warp_events"], src.map(family)["warp_events"])
        original = src.map((96, 53))["object_events"]
        residents = game.map(FLOORS[-1])["object_events"]
        for attr in ("graphics_id", "flag", "script"):
            self.assertEqual([npc[attr] for npc in residents], [npc[attr] for npc in original])
        self.assertNotIn(original[0]["script"],
                         [obj["script"] for obj in game.map((96, 53))["object_events"]])
        for i, key in enumerate(FLOORS):
            self.assertEqual(M["grid"](game, key), M["floor"](i+1))
            for warp in game.map(key)["warp_events"]:
                dest = next(k for k, v in game.ids.items() if v == warp["dest_map"])
                opposite = game.map(dest)["warp_events"][int(warp["dest_warp_id"])]
                self.assertEqual(opposite["dest_map"], game.ids[key])

    def check_proof(self, ed, old, rom):
        with ZipFile(ROOT/"Aqui/mansao"/(ed+".zip")) as z:
            log = json.loads(z.read("prova.json"))
            self.assertEqual(log["base"], sha256(old).hexdigest())
            self.assertEqual(log["rom"], sha256(rom).hexdigest())
            self.assertEqual(log["save"], sha256(z.read("cobertura.sav")).hexdigest())
            for label, row in log["passos"].items():
                self.assertEqual(row["sha256"], sha256(z.read(label+".png")).hexdigest())
            for label, expected in {
                "calcada": [37, 8, 14, 12, True],
                "retomar-casa": [96, 53, 4, 8, True],
                "continuar": [96, 115, 7, 5, True],
                "revanche": [96, 115, 7, 5, False],
                "saida": [37, 8, 19, 12, True],
                "retorno-loja": [37, 8, 19, 17, True],
                "chegada-bill": [37, 46, 20, 6, True],
            }.items():
                self.assertEqual(log["passos"][label]["estado"], expected)
