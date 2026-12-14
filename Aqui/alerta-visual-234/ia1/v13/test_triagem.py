"""Controles de leitura e conferência das partidas do par de referência."""
from hashlib import sha256
import json
import unittest
from zipfile import ZipFile

from triagem import HERE, ROCK, WATER, edges, level_zero, rocks, map_headers, pointer
from grupos import TABLE


class TestTriagem(unittest.TestCase):
    def test_pedras(self):
        self.assertEqual(list(rocks(ROCK, 2, 2)), [(0, 0, ROCK)])
        for part in range(4):
            cells = [0x170] * 4
            cells[part] = ROCK[part]
            self.assertEqual(list(rocks(cells, 2, 2)), [(0, 0, tuple(cells))])
        self.assertEqual(list(rocks([ROCK[1]], 1, 1)), [(-1, 0, None)])

    def test_extremos_de_linha(self):
        self.assertEqual(list(edges([WATER, 9, WATER, 9], 2, 2)), [])
        self.assertEqual(list(edges([9, WATER, 8, WATER, 8, 8, 9, WATER], 2, 4)),
                         [(0, 0, 1), (0, 3, 3)])

    def test_altura_e_colisao(self):
        for dry in (0x3009, 0x4009, 0x0409):
            self.assertFalse(list(level_zero([dry, 0x112B], 2, 1)))
        self.assertEqual(list(level_zero([0x112B, 9, 0x112B], 3, 1)),
                         [(1, 0, 0, 0), (1, 0, 2, 0)])
        self.assertEqual(list(level_zero([0x112B, 9, 0x112B], 1, 3)),
                         [(0, 1, 0, 0), (0, 1, 0, 2)])

    def test_grupo_realocado(self):
        for ed in ("Normal", "Hard"):
            rom = HERE.parents[3] / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba"
            raw = bytearray(rom.read_bytes())
            maps = {(g, n) for g, n, _ in map_headers(raw)}
            self.assertIn((96, 6), maps)
            self.assertEqual(len(maps), 2048)
            group = pointer(raw, TABLE + 96 * 4)
            raw[group] ^= 1
            with self.assertRaisesRegex(ValueError, "seis mapas"):
                list(map_headers(raw))
            raw[group] ^= 1
            raw[pointer(raw, group + 24) + 18] ^= 1
            with self.assertRaisesRegex(ValueError, "Layout"):
                list(map_headers(raw))

    def test_provas(self):
        ref = json.loads((HERE / "publicacao.json").read_bytes())
        with ZipFile(HERE / "provas.zip") as z, ZipFile(HERE / "water-path.zip") as saves:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(saves.namelist()), 6)
            for ed, row in ref["edicoes"].items():
                def read(name):
                    return json.loads(z.read(f"{ed}/{name}.json"))

                self.assertEqual(row["sha256_publico"], row["sha256"])
                self.assertEqual(len(read("registros")["portos"]), 4)
                self.assertEqual(len(read("margens")["cenas"]), 7)
                self.assertEqual(len(read("npc/retorno/saves")), 17)
                self.assertEqual({a["trainer"] for a in read("npc/retorno/encontros").values()},
                                 {925, 926})
                for name in ("registros", "margens", "rota115", "agua", "npc/depois/data"):
                    self.assertEqual(read(name)["rom"], row["sha256"])
                previous = read("base-243/agua")
                self.assertEqual(previous["rom"], row["sha256_base_243"])
                runs = read("agua")["cenas"]
                self.assertEqual(len(runs), 3)
                for case, old in zip(runs, previous["cenas"], strict=True):
                    start = case["quadros"][0]["arquivo"].replace("-terra.png", ".sav")
                    self.assertEqual(sha256(saves.read(f"{ed}/{start}")).hexdigest(), case["inicio"])
                    path = case["percurso"]
                    self.assertEqual(path, old["percurso"])
                    self.assertEqual(path[1:5], path[5:][::-1])
                    self.assertEqual(path[4][:2], [path[2][0] + 2, path[2][1]])
                    self.assertTrue(all(not surf for _, _, surf in path))


if __name__ == "__main__":
    unittest.main()
