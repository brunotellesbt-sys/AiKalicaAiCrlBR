"""Verificar o contorno de Surf, o projeto do Porymap e o retorno no mGBA."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path
from struct import unpack, pack_into
from unittest import TestCase
from zipfile import ZipFile
import json
import sys

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "mods/hoenn/gen1-4-mar-aberto"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, terrain, EVENTS

BUILD = run_path(str(P / "montar.py"))
PLAN = run_path(str(P / "recifes.py"))
ENTRIES = run_path(str(P / "oficina.py"))["entries"]()
ED = ("Normal", "Hard")


def squares(game):
    count = 0
    for lid, offset in game.layouts.items():
        if (lid, 0) not in game.banks:
            continue
        w, h, data, *_ = terrain(game.data, offset)
        v = unpack(f"<{w*h}H", data)
        for i, a in enumerate(v[:-w]):
            if a in (0x15F9, 0x1643) and i % w < w - 1 and a == v[i + 1] == v[i + w] == v[i + w + 1]:
                count += 1
    return count


class MarAberto(TestCase):
    def test_grade(self):
        self.assertEqual(len(ENTRIES), 436)
        self.assertEqual(sum(map(len, ENTRIES.values())), 11468)
        for ed in ED:
            raw = rom_at_layer(ROOT, ed, P.name)
            parent = BUILD["parent"](raw, ed)
            self.assertEqual(BUILD["install"](parent, ed), raw)
            current, old = Campaign(raw), Campaign(parent)
            if ed == "Normal":
                self.assertEqual(PLAN["grade"](old), (P / "grade.tsv").read_text())
                self.assertEqual(squares(old), 6793)
            self.assertEqual(squares(current), 0)
            table = BUILD["tables"](ENTRIES, old)
            self.assertEqual(raw[0x50C400 : 0x50C400 + len(table)], table)
            opened = 0
            for key, changes in ENTRIES.items():
                lid = old.lids[key]
                w, h, data, *_ = terrain(parent, old.layouts[lid])
                after = bytearray(data)
                m = old.map(key)
                self.assertEqual(current.map(key), m)
                events = {(e["x"], e["y"]) for kind in EVENTS for e in m[kind]}
                for x, y, a, b in changes:
                    i = 2 * (y * w + x)
                    self.assertEqual(int.from_bytes(after[i : i + 2], "little"), a)
                    self.assertNotIn((x, y), events)
                    self.assertTrue(a & 0xC00)
                    self.assertIn(b, (0x1170, 0x112B, 0x1570, 0x152B))
                    if not b & 0xC00:
                        self.assertTrue(0 < x < w - 1 and 0 < y < h - 1)
                        opened += 1
                    pack_into("<H", after, i, b)
                self.assertEqual(after, terrain(raw, current.layouts[lid])[2])
            self.assertEqual(opened, 5008)
            for key, (left, right, start, end) in PLAN["CHANNEL"].items():
                w, h, data, *_ = terrain(raw, current.layouts[current.lids[key]])
                v = unpack(f"<{w*h}H", data)
                for y in range(start, end + 1):
                    self.assertEqual(
                        v[y * w + left : y * w + right + 1], (0x15F9,) + (0x1170,) * 5 + (0x15F9,)
                    )

    def test_campo(self):
        for ed in ED:
            rom = sha256(rom_at_layer(ROOT, ed, P.name)).hexdigest()
            report = json.loads((P / "provas" / (ed + ".json")).read_bytes())
            self.assertEqual(report["rom"], rom)
            self.assertEqual(
                {k: v[2] for k, v in report["mapas"].items()},
                {"%d.%d" % key: len(rows) for key, rows in ENTRIES.items()} | {"76.17": 35},
            )
            lavender = json.loads((P / "provas" / f"lavender-{ed}.json").read_bytes())
            self.assertEqual(lavender["rom"], rom)
            self.assertEqual(len(lavender["travessias"]), 11)
            self.assertEqual(len(lavender["cais"]), 3)
            for label, src, key, dest, back in lavender["travessias"]:
                self.assertEqual(src, back)
                self.assertNotEqual(src[:2], dest[:2])
            with ZipFile(P / "provas" / (ed + ".zip")) as z:
                doc = json.loads(z.read("campo.json"))
                self.assertEqual(doc["rom"], rom)
                self.assertEqual(len(doc["casos"]), 14)
                for name, case in doc["casos"].items():
                    path = case["ida_volta"]
                    self.assertEqual(path[0], path[-1])
                    self.assertEqual(path[0], case["retomada"])
                    self.assertGreater(len(set(map(tuple, path))), 1)
                    for part in ("antes", "depois"):
                        battery = z.read(f"{name}-{part}.sav")
                        self.assertEqual(sha256(battery).hexdigest(), case[part])
                    for part in ("antes", "continue", "ida"):
                        self.assertTrue(z.read(f"{name}-{part}.png").startswith(b"\x89PNG"))
                self.assertEqual(doc["casos"]["barco"]["bloqueios"], "LL")
                self.assertEqual(len(doc["casos"]["canal"]["ida_volta"]), 51)
