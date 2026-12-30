"""Projeção da Rota 14, caminhadas de Surf e preservação das outras câmeras."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-orla14"
M = run_path(str(MOD / "montar.py"))
DIR = M["DIRECTORY"]
ROUTE, WEST, COAST, EAST = M["ORIGINS"]
Campaign = M["Campaign"]


def index(game):
    """Ler até a sentinela real e resolver os padrões 2×2, mesmo se realocados."""
    result = {}
    for i in range(54):  # 53 câmeras após as curvas de Hoenn e a sentinela
        address, off, size = unpack_from("<IHH", game.data, DIR + i * 8)
        if not address:
            return result
        assert address not in result and size % 6 == 0
        bands = []
        for j in range(DIR + off, DIR + off + size, 6):
            x, u, y, v, r = unpack_from("<4BH", game.data, j)
            art = (
                (r & 1023,) * 4
                if r & 0x8000
                else unpack_from("<4H", game.data, DIR + r)
            )
            bands.append((x - 7, u - 7, y - 7, v - 7, art))
        result[address] = bands
    raise AssertionError("Diretório sem sentinela")


def ptr(game, key):
    if key == (36, 58):
        return unpack_from("<I", game.data, game.headers[key] + 12)[0]
    return 0x08000000 + game.layouts[game.lids[key]]


def projection(game, table, key, x, y):
    dx, dy = M["ORIGINS"].get(key, (0, 0))
    x -= dx
    y -= dy
    desc, raw, *_ = game.layout(game.lids[key])
    w = desc["width"]
    if 0 <= x < w and 0 <= y < desc["height"]:
        return unpack_from("<H", raw, 2 * (x + y * w))[0] & 1023
    for a, b, c, d, art in table[ptr(game, key)]:
        if a <= x <= b and c <= y <= d:
            return art[(x + 7) % 2 + 2 * ((y + 7) % 2)]
    raise AssertionError((key, x, y))


class Shore(TestCase):
    def test_editions(self):
        meta = json.loads((MOD / "manifest.json").read_bytes())
        self.assertEqual(meta["arquivos"], ["data/layouts/J505/map.bin"])
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = M["parent"](rom, ed)
                self.assertEqual(sha256(base).hexdigest(), meta[ed]["parent_sha256"])
                self.assertEqual(M["install"](base, ed), rom)
                before, after = Campaign(base), Campaign(rom)
                old, new = index(before), index(after)
                self.assertEqual((len(old), len(new)), (39, 45))
                self.assertEqual(
                    new.keys() - old.keys(),
                    {
                        ptr(after, k)
                        for k in (COAST, EAST, (36, 56), (36, 58), (36, 59), (95, 11))
                    },
                )
                for key in old.keys() - {ptr(after, k) for k in (WEST, ROUTE)}:
                    self.assertEqual(new[key], old[key], hex(key))
                route = ptr(after, ROUTE)
                self.assertEqual(new[route][-len(old[route]) :], old[route])
                for key in (WEST, COAST, EAST, (36, 56), (36, 58), (36, 59)):
                    self.assertEqual(
                        before.layout(before.lids[key])[1],
                        after.layout(after.lids[key])[1],
                    )

                # Só uma pedra de profundidade no limite. A conexão nativa
                # desenha a passagem por cima da moldura quando existe.
                for key, w, h in [
                    ((36, 56), 30, 30),
                    ((36, 58), 17, 13),
                    ((36, 59), 17, 13),
                ]:
                    for x, y, dx, dy in [
                        (0, 3, -1, 0),
                        (3, h - 1, 0, 1),
                    ]:
                        self.assertEqual(
                            [
                                projection(after, new, key, x + dx * i, y + dy * i)
                                for i in range(1, 8)
                            ],
                            [0x243] + [0x12B] * 6,
                        )
                    # O norte de Navel é a saída livre para Coast11.
                    self.assertEqual(
                        [projection(after, new, key, 3, -i) for i in range(1, 8)],
                        [0x12B if key == (36, 59) else 0x243] + [0x12B] * 6,
                    )
                    self.assertEqual(projection(after, new, key, w + 2, 9), 0x12B)

                self.assertEqual(
                    unpack_from("<I", rom, DIR - 12)[0], ptr(after, (36, 58))
                )
                for i in range(1, 8):
                    self.assertEqual(projection(after, new, (36, 59), 7, -i), 0x243)
                    self.assertEqual(projection(after, new, (36, 58), 7, -i), 0x12B)
                    self.assertEqual(projection(after, new, (95, 11), -i, 9), 0x243)
                    self.assertEqual(projection(after, new, (36, 58), 16 + i, 3), 0x243)

                def cells(g):
                    return list(iter_unpack("<24H", g.layout(g.lids[ROUTE])[1]))

                prev, grid = cells(before), cells(after)
                delta = []
                for y, row in enumerate(grid):
                    for x, val in enumerate(row):
                        if val != prev[y][x]:
                            self.assertEqual(val >> 10, prev[y][x] >> 10)
                            delta.append((x, y, prev[y][x], val))
                self.assertEqual(delta, M["edits"]())
                # Coast26 lê a grade diretamente. As câmeras laterais usam o fundo.
                for key, x0 in [(WEST, 12), (EAST, 18)]:
                    for y in range(53, 60):
                        for x in range(x0, 24):
                            self.assertEqual(
                                projection(after, new, key, x, y),
                                grid[y][x] & 1023,
                                (key, x, y),
                            )
                self.assertEqual(
                    [grid[y][x] & 1023 for x, y in [(22, 58), (18, 59)]]
                    + [projection(after, new, WEST, 16, 60)],
                    [0x131] * 3,
                )
                self.assertEqual([grid[59][x] & 1023 for x in [19, 20]], [0x12B] * 2)
                self.assertEqual(
                    [projection(after, new, COAST, x, 60) for x in [16, 17, 18]],
                    [0x131, 0x243, 0x243],
                )
                for x in (16, 17):
                    self.assertEqual(
                        [grid[y][x] & 1023 for y in range(56, 60)],
                        [0x13, 0x22, 0x23, 0x122 if x == 16 else 0x123],
                    )

    def test_field(self):
        manifest = json.loads((MOD / "manifest.json").read_text())
        for folder, record in [("", "trajeto"), ("campo", "campo"), ("ilhas", "campo")]:
            paths = []
            for ed in ("Normal", "Hard"):
                with ZipFile(MOD / "provas" / folder / f"{ed}.zip") as z:
                    self.assertIsNone(z.testzip())
                    log = json.loads(z.read(record + ".json"))
                    self.assertEqual(log["rom"], manifest[ed]["rom_sha256"])
                    for name, digest in log.get("saves", {}).items():
                        self.assertEqual(
                            sha256(z.read(name + ".sav")).hexdigest(), digest
                        )
                    photos = {s[-1]: tuple(s[1:5]) for s in log["passos"] if s[-1]}
                    self.assertEqual(
                        {k + ".png" for k in photos},
                        {k for k in z.namelist() if k.endswith(".png")},
                    )
                    if not folder:
                        self.assertEqual(photos["oeste-continue"], photos["volta"])
                        self.assertEqual(photos["leste-continue"], (*COAST, 0, 0))
                    elif folder == "campo":
                        self.assertEqual(photos["pallet-20"], (37, 8, 3, 0))
                        self.assertEqual(photos["pallet-41"], (37, 0, 10, 26))
                        self.assertEqual(photos["telhado-04"], (37, 49, 10, 13))
                    else:
                        self.assertEqual(photos["birth-00"], photos["birth-45"])
                        self.assertEqual(photos["navel-04"], (36, 59, 5, 0))
                    paths.append(log["passos"])
            self.assertEqual(*paths)
