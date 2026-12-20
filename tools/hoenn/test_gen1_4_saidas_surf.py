"""Regressões do cais de Four Island e dos traços de Surf no Atlas."""

import json
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest import TestCase

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-saidas-surf"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/saidas-surf"
audit = run_path(str(MOD / "auditar.py"))
build = audit["layer"]
from campanha import Campaign, EVENTS
from atlas_journey import read


class SaidasSurf(TestCase):
    def test_grade_e_atlas(self):
        for ed in ("Normal", "Hard"):
            raw = rom_at_layer(ROOT, ed, MOD.name)
            prior = build["parent"](raw, ed)
            self.assertEqual(build["install"](prior, ed), raw)
            old = Campaign(prior)
            new = Campaign(raw)
            deltas = build["plan"](old)
            self.assertEqual(build["patch"](prior, deltas), raw)
            for k, changes in deltas.items():
                row = old.map(k)
                events = {
                    (e["x"], e["y"]) for category in EVENTS for e in row[category]
                }
                self.assertFalse(
                    events.intersection((x, y) for x, y, _, _ in changes), k
                )
            # A referência é a arte das duas escalas da base #311.
            for scale in (1, 2):
                self.assertEqual(read(prior, scale), read(raw, scale))
            report = audit["inspect"](raw)
            self.assertEqual(report, json.loads((PROOF / "atlas.json").read_bytes()))
            self.assertTrue(all(p["caminho"] for p in report["via_mapa"]))
            for source, targets in build["links"]().items():
                for dest, (direction, offset) in targets.items():
                    self.assertIn(
                        dict(direction=direction, offset=offset, map=new.ids[dest]),
                        new.map(source)["connections"],
                    )
            for tag, k, d, j, i, t, width in build["PASSAGES"]:

                def side(key, direction):
                    tiles = build["grid"](new, key)
                    return {
                        "up": tiles[0],
                        "down": tiles[-1],
                        "left": [row[0] for row in tiles],
                        "right": [row[-1] for row in tiles],
                    }[direction]

                src = side(k, d)
                dst = side(j, build["INVERSE"][d])
                opened = [
                    u
                    for u, a in enumerate(src)
                    if not a & 0xC00
                    and 0 <= u - i + t < len(dst)
                    and not dst[u - i + t] & 0xC00
                ]
                self.assertEqual(opened, list(range(i, i + width)), tag)
            # A projeção antiga de J633 tinha os três patamares em
            # border.bin. As duas câmeras devem enxergá-los na grade.
            two = build["grid"](new, (37, 13))
            self.assertEqual(len(two), 24)
            coast = run_path(str(MOD.parent / "gen1-4-encosta/grade.py"))["coast"]()
            for y in range(20, 24):
                for x in range(16, 40):
                    mid = coast[64 * y + x]
                    if mid != 0x12B:
                        self.assertEqual(two[y][x], 0x400 | mid)
            for lid in (1146, 1147):
                for bank in (0, 1):
                    self.assertEqual(new.banks[lid, bank], new.banks[633, bank])
            self.assertTrue(all(t & 0xC00 for t in build["grid"](new, (95, 36))[0]))
            four = build["grid"](new, (37, 15))
            for x in range(34):
                if x in (28, 29):  # Os quatro quadrantes do bloco de gelo
                    self.assertEqual(
                        [four[y][x] for y in [38, 39]],
                        [0x125E + x - 28, 0x164C + x - 28],
                    )
                else:
                    self.assertEqual(four[39][x], 0x112B if 9 <= x <= 14 else 0x1643)
            self.assertEqual(
                [y for y in range(27, 40) if not four[y][0] & 0xC00],
                list(range(30, 36)),
            )

    def test_mgba(self):
        for ed in ("Normal", "Hard"):
            data = rom_at_layer(ROOT, ed, MOD.name)
            proof = json.loads((PROOF / ed / "visita.json").read_bytes())
            self.assertEqual(proof["rom"], sha256(data).hexdigest())
            for tag, k, d, j, i, t, width in build["PASSAGES"]:
                path = proof["passagens"][tag]
                self.assertEqual(
                    [path[0][1], path[-1][1]], [256 * j[0] + j[1], 256 * k[0] + k[1]]
                )
                self.assertTrue(all(step[-1] == 8 for step in path))
                self.assertEqual(
                    [row[:4] for row in proof["cameras"][tag]],
                    [[*k, i, width], [*j, t, width], [*k, i, width]],
                )
                for suffix in ("-ida", "-volta"):
                    self.assertIn(tag + suffix, proof["telas"])
            self.assertIn(["D", 0x5C1D, 3, 3, 8], proof["passagens"]["four"])
            self.assertEqual(
                proof["passagens"]["oeste"],
                [["L", 0x5C14, 7, 3, 8], ["R", 0x250F, 0, 32, 8]],
            )
            self.assertIn(["R", 0x5F24, 0, 1, 8], proof["passagens"]["two"])
            for name in (
                "barco",
                "gelo",
                "canal",
                "two-porto",
                "two-encosta",
                "two-leste",
            ):
                self.assertIn(name, proof["telas"])
            for name, digest in proof["telas"].items():
                self.assertEqual(
                    sha256((PROOF / ed / (name + ".png")).read_bytes()).hexdigest(),
                    digest,
                )
