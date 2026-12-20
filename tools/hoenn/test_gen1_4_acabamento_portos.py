"""Acabamento visível no mGBA e passagem de Six e Seven Island nas duas edições."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-acabamento-portos"
PROOF = ROOT / "Aqui/ia6-kanto/acabamento-portos"
mod = run_path(str(PACK / "montar.py"))
from campanha import Campaign
from mapa import pointer


class Ports(TestCase):
    def test_both_editions(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / f"{ed}.zip") as z:
                raw = rom_at_layer(ROOT, ed, PACK.name)
                old = mod["parent"](raw, ed)
                self.assertEqual(mod["install"](old, ed), raw)
                game, prior = Campaign(raw), Campaign(old)
                log = json.loads(z.read("campo.json"))
                self.assertEqual(log["roms"], [sha256(b).hexdigest() for b in (old, raw)])
                self.assertEqual(game.map((37, 59)), mod["trainer"](prior))
                self.assertEqual(log["rota-72"], [[95, 95, 4, 12], True])
                self.assertEqual(log["desembarque"], [[37, 18, 12, 28], False])
                self.assertEqual(log["embarque"], [[37, 18, 13, 28], True])
                self.assertEqual(log["reaberto-sete"], log["continue-sete"])
                self.assertEqual(log["reaberto-seis"], [[37, 18, 15, 38], True])
                self.assertIn(["D", [37, 56, 7, 78], False], log["passos"])
                self.assertIn(["R", [37, 56, 7, 78], True], log["passos"])
                self.assertIn(["L", [37, 56, 7, 78], True], log["passos"])
                self.check_edges(z)
                self.check_cliff(game)
                self.check_coast(old, raw)
                # As casas e a passagem de Surf compartilham bancos com outros mapas.
                # Verificar se algum deles usava as peças novas antes desta edição.
                shared = set()
                for key, lid in prior.lids.items():
                    bank = pointer(old, prior.layouts[lid]+20)
                    for owner, slots in (((37, 56), range(0x370, 0x373)),
                                         ((37, 59), range(0x3FB, 0x3FF))):
                        source = pointer(old, prior.layouts[prior.lids[owner]]+20)
                        if pointer(old, bank+16) == pointer(old, source+16):
                            shared.add(key)
                            used = {cell & 1023 for cell in mod["grid"](prior, key)[2]}
                            self.assertFalse(used.intersection(slots), key)
                self.assertTrue({(37, 56), (37, 59)} <= shared)

    def check_coast(self, old, raw):
        def projections(rom):
            count, = unpack_from("<I", rom, 0x479B00)
            keys = unpack_from(f"<{count}I", rom, 0x479B04)
            self.assertEqual(list(keys), sorted(set(keys)))
            return set(keys)
        before, after = projections(old), projections(raw)
        self.assertEqual(len(before), 422)
        # Três pontos só de câmera em Coast 30, fora da grade de jogo.
        extra = {(94 << 24) | (24 << 16) | (14 << 8) | (y + 7) for y in range(12, 15)}
        self.assertEqual(after, before | extra)

    def check_cliff(self, game):
        w, _, words = mod["grid"](game, (37, 59))
        self.assertEqual(words[6*w+9] >> 12, 3)
        for y in range(2, 9):
            self.assertEqual(words[y*w+23], 0x1643)
        for x in range(11, 23):
            self.assertEqual(words[8*w+x] & 0xFC00, 0x1000)
            self.assertTrue(words[9*w+x] & 0x400)
        for y in range(9, 20):
            self.assertTrue(words[y*w+23] & 0x400)

    def check_edges(self, z):
        self.assertEqual(len(mod["PORTS"]), 13)
        for key in mod["PORTS"]:
            label = "%d.%d.png" % key
            before, after = (Image.open(BytesIO(z.read(v + label))).convert("RGB")
                             for v in ("antes-", "depois-"))
            for y in (58, 59, 60, 61, 62, 63, 71):
                # Amostrar o pixel de fora da parede e o canto da base.
                r, g, b = before.getpixel((143, y))
                # À noite o filtro azula até a grama. O verde ainda supera
                # o vermelho e fica muito mais próximo do azul que na água.
                self.assertGreater(g, r, (key, y))
                self.assertGreater(g - r, b - g, (key, y))
                r, g, b = after.getpixel((143, y))
                if key in ((37, 8), (96, 9)):
                    self.assertGreater(g, b, key)
                    self.assertGreater(r, g, key)
                else:
                    self.assertGreater(b, max(r, g), key)
                    self.assertGreater(b - g, g - r, (key, y))
                self.assertEqual(before.getpixel((142, y)), after.getpixel((142, y)))

    def test_rival(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / f"{ed}.zip") as z:
                raw = rom_at_layer(ROOT, ed, PACK.name)
                old = mod["parent"](raw, ed)
                api = mod["rival"]
                text = api["EventScripts"](0)
                text.text("old", "Call your rival here\nfor a port duel?")
                self.assertIn(text.resolve(), old)
                self.assertNotIn(text.resolve(), raw)
                self.assertEqual(raw[0x4E8454:0x4E8458], api["thumb_bl"](0x4E8454, 0x4E8468))
                self.assertEqual(json.loads(z.read("rival/4/perfis.json")),
                                 {"Red": "MAY", "Leaf": "BRENDAN", "Brendan": "LEAF", "May": "RED"})
                for i, threshold in enumerate((6, 10, 14, 17)):
                    _, mid, xy, _, _ = api["SITES"][i]
                    ev = pointer(raw, api["map_header"](raw, mid)+4)
                    first = pointer(raw, ev+4)
                    obj, = (p for p in range(first, first+24*raw[ev], 24)
                            if raw[p+1:p+3] == api["half"](0x3efd))
                    entry = pointer(raw, obj+16)
                    self.assertEqual(raw[obj:obj+24], old[obj:obj+24])
                    self.assertEqual(raw[entry], 5)
                    script = pointer(raw, entry+1)
                    self.assertEqual(raw[script:script+3], b"\x6a\x5a\x23")
                    directory = f"rival/{i}/"
                    row = json.loads(z.read(directory+"marco.json"))
                    self.assertEqual(row["rom"], sha256(raw).hexdigest())
                    self.assertEqual(row["threshold"], threshold)
                    self.assertEqual(row["before"], [[], [], [], []])
                    self.assertEqual(row["active"], [[list(xy)] if j == i else [] for j in range(4)])
                    self.assertEqual(row["after"], row["before"])
                    self.assertEqual(row["saved"], 0x6D40 | ((2 << i)-1))
                    self.assertEqual(row["win"], 1312+i)
                    self.assertEqual(row["loss"], row["win"])
                    result = json.loads(z.read(directory+"resultado.json"))
                    fights = [x for x in result["etapas"] if "duelo" in x]
                    self.assertEqual([x["resultado"] for x in fights], [2, 1])
                    for fight in fights:
                        self.assertEqual(fight["treinador"], row["win"])
                        self.assertEqual(fight["estado_inicial"]["portos"], row["previous"])
                    self.assertEqual(fights[0]["estado_final"]["portos"], row["previous"])
                    self.assertEqual(fights[1]["estado_final"]["portos"], row["saved"])
                    for step in ("antigo", "sem-atendente", "direto", "continue", "revanche",
                                 "derrota-ponto", "vitoria-aberta", "passagem"):
                        self.assertEqual(Image.open(BytesIO(z.read(directory+step+".png"))).size, (240, 160))
