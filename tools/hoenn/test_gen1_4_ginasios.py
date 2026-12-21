"""Os dois cartuchos precisam ter a mesma rota, arte e ordem de abordagem."""

import json
import sys
from pathlib import Path
from runpy import run_path
from struct import unpack_from, pack_into
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_plantas import distinct

ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "mods/hoenn/gen1-4-ginasios"
build = run_path(str(LAYER / "montar.py"))
from campanha import Campaign
from cenarios import terrain, palette
from montar_plantas import pointer, room
from percursos import SPECS, check, flood, geometry, leader
from plantas import layout
from revisar_tiles import read_map


class GinasiosExtras(TestCase):
    def test_plantas_distintas(self):
        self.assertTrue(distinct([turns for _, _, _, turns, _ in SPECS]))

    def test_detecta_atalho(self):
        for i, (_, w, h, *_) in enumerate(SPECS):
            area, _, students = geometry(i)
            with self.subTest(sala=i), self.assertRaises(AssertionError):
                check(i, area | {(w // 2 + 1, h - 4)}, students)

    def test_cartuchos(self):
        for ed in ("Normal", "Hard"):
            data = rom_at_layer(ROOT, ed, LAYER.name)
            parent = build["parent"](data, ed)
            self.assertEqual(build["install"](parent, ed), data)
            # Reproduzir as edições do Porymap em memória e comparar a ROM inteira.
            original = Campaign(parent)
            prepared, edits = build["prepare"](original)
            rebuilt = bytearray(prepared)
            game = Campaign(data)
            classics = {
                k: name
                for k, name in original.names.items()
                if "_Gym" in name and k in original.headers
            }
            self.assertEqual(
                len({name.split("_Gym")[0] for name in classics.values()}), 16
            )
            for key, name in classics.items():
                with self.subTest(edicao=ed, classico=name):
                    self.assertEqual(original.map(key), game.map(key))
                    self.assertEqual(
                        original.layout(original.lids[key]), game.layout(game.lids[key])
                    )
                    for primary in (0, 1):
                        bank = original.banks[original.lids[key], primary][9:]
                        self.assertTrue(
                            original.resources[bank] == game.resources[bank]
                        )
            for i, (_, w, h, *_) in enumerate(SPECS):
                with self.subTest(edicao=ed, sala=i):
                    pos, _, _ = room(prepared, i)
                    for x, y, old, new in edits[i]:
                        p = pos + 2 * (x + y * w)
                        self.assertEqual(unpack_from("<H", rebuilt, p)[0], old)
                        pack_into("<H", rebuilt, p, new)
                    self.conferir_sala(game, i, w, h)
            self.assertTrue(rebuilt == data, ed)

    def conferir_sala(self, game, i, w, h):
        data = game.data
        pos, obj, bank = room(data, i)
        flags = pointer(data, bank + 16)
        art = read_map((game, game), (87, i), None)[1]
        expected, path, pupils = geometry(i)
        surface = terrain(i)
        colors = bytes(
            ((c >> s) & 255) // 8 * 255 // 31 for c in palette(i) for s in (16, 8, 0)
        )
        decoded = {}
        walkable = set()
        for j, word in enumerate(unpack_from(f"<{w*h}H", data, pos)):
            p = j % w, j // w
            tile = word & 1023
            self.assertTrue(art.contains(tile))
            self.assertEqual(word >> 12, 3)
            door = p[1] == h - 1 and w // 2 <= p[0] <= w // 2 + 1
            self.assertEqual(data[flags + 2 * (tile & 511)], 0x65 if door else 0)
            if not word & 0xC00:
                walkable.add(p)
            if door:
                continue
            if tile not in decoded:
                decoded[tile] = art.image(tile).tobytes()
            stamp = surface[p].copy()
            stamp.putpalette(colors)
            self.assertTrue(
                stamp.point([1, *range(1, 256)]).convert("RGB").tobytes()
                == decoded[tile],
                (p, tile),
            )
        self.assertEqual(walkable, expected)
        coords = [unpack_from("<hh", data, obj + 24 * k + 4) for k in range(6)]
        self.assertEqual(coords[:2], [leader(i), (w // 2 + 2, h - 3)])
        actual = []
        for k in range(2, 6):
            off = obj + 24 * k
            self.assertEqual((data[off + 12], data[off + 14]), (1, 6))
            actual.append((*coords[k], data[off + 9]))
        self.assertEqual(actual, pupils)
        check(i, walkable, actual)
        # Mesmo ignorando a colisão dos NPCs, cada passo é indispensável.
        for cut in path[1:]:
            self.assertNotIn(leader(i), flood(walkable - {cut}, path[0]), cut)

    def test_partidas(self):
        builds = json.loads((LAYER / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with ZipFile(LAYER / "provas" / f"{ed}.zip") as z:
                self.assertIsNone(z.testzip())
                for i, (_, w, h, _, gates) in enumerate(SPECS):
                    with self.subTest(edicao=ed, sala=i):
                        for mode in ("antes", "legado", "depois"):
                            record = json.loads(z.read(f"{mode}/{i}.json"))
                            field = "parent_sha256" if mode == "antes" else "rom_sha256"
                            self.assertEqual(record["sha256"], builds[ed][field])
                            self.assertEqual(record["mapa"], [87, i])
                            self.assertEqual(record["edicao"], ed)
                            if mode == "antes":
                                old = tuple(record["antes"])
                                cells, _, props, _ = layout(i)
                                self.assertIn(old, cells - set(props))
                                self.assertNotIn(old, geometry(i)[0])
                            if mode == "legado":
                                self.assertEqual(record["depois"], [w // 2, h - 3])
                                self.assertEqual(record["blocos"], w * h)
                        self.assertEqual(record["passos"], len(geometry(i)[1]) - 1)
                        self.assertEqual(record["lider"], 1760 + i)
                        self.assertEqual(
                            [
                                (r["trainer"], tuple(r["trigger"]), r["distance"])
                                for r in record["alunos"]
                            ],
                            [(1769 + i * 4 + k, g[:2], 3) for k, g in enumerate(gates)],
                        )
                        for step in ("meio", "saida"):
                            self.assertGreater(len(z.read(f"depois/{i}-{step}.sav")), 0)
