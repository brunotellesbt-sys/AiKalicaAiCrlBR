"""Alinhamento, sobrevivência dos saves, rotas reversíveis e escopo da borda."""

import json, struct, sys, unittest
from pathlib import Path
from runpy import run_path
from zipfile import ZipFile
from gen1_4_downloads import CURRENT, before_estuary

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-recuo"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/recuo"
sys.path.insert(0, str(PROOF))
from ledges import graph, map_headers, pointer

M = run_path(str(PACK / "montar.py"))
MANIFEST = json.loads((PACK / "manifest.json").read_bytes())
PRIOR = json.loads((PACK.parent / "gen1-4-lavender-norte/manifest.json").read_bytes())


def block(data, n, x, y):
    w, h, a = M["terrain"](data, n >> 8, n & 255)
    return struct.unpack_from("<H", data, a + 2 * (w * y + x))[0]


def each():
    for ed, row in MANIFEST.items():
        data = before_estuary(ROOT, ed)
        if CURRENT in ("mods/hoenn/gen1-4-estojo/manifest.json", "mods/hoenn/gen1-4-foz/manifest.json"):
            card = run_path(str(PACK.parent / "gen1-4-estojo/montar.py"))
            data = card["parent"](data, ed)
        yield ed, row, data


class Recuo(unittest.TestCase):
    def test_alignment(self):
        for ed, row, data in each():
            for y in range(11, 15):
                self.assertEqual(block(data, 0x2508, 4, y), 0x112C)
            self.assertEqual(
                [block(data, 0x2508, 5, y) for y in range(11, 15)],
                [0x07E4, 0x07EA, 0x07ED, 0x07EF],
            )
            self.assertEqual(
                [block(data, 0x2508, x, 15) for x in range(4, 12)],
                [0x112B, 0xF3F8] + [0xF3F9] * 5 + [0xF3FA],
            )
            self.assertEqual(block(data, 0x2508, 7, 14), 0x33F6)
            self.assertEqual(
                [block(data, 0x2508, x, 17) for x in (9, 10)], [0x32D3, 0x32D5]
            )
            self.assertEqual(
                [
                    (g, n)
                    for g, n, h in map_headers(data)
                    if pointer(data, h) == M["LAYOUT"]
                ],
                [(0, 19)],
            )
            self.assertEqual(data[M["DRAW"] : M["DRAW"] + 4], M["border_call"]())

    def test_build(self):
        for ed, row, data in each():
            self.assertEqual(row["parent_sha256"], PRIOR[ed]["rom_sha256"])
            self.assertEqual(
                row["bps_sha256"], M["sha"]((PACK / (ed + ".bps")).read_bytes())
            )
            self.assertEqual(M["sha"](data), row["rom_sha256"])
            old = M["parent"](data, ed)
            self.assertEqual(M["install"](old, ed), data)
            with self.assertRaises(ValueError):
                M["install"](data, ed)
            blobs = M["routines"](data, row)
            self.assertEqual(M["transform"](old, *blobs), data)
            damaged = bytearray(old)
            for pos, original, repl in M["changes"](old, *blobs):
                self.assertEqual(len(original), len(repl))
                damaged[pos] ^= 1
                with self.assertRaises(ValueError):
                    M["transform"](damaged, *blobs)
                damaged[pos] ^= 1
            for n in (3, 19, 20, 0, 13, 29, 0x4C11):
                w, h, p = M["terrain"](data, n >> 8, n & 255)
                self.assertEqual(data[p : p + w * h * 2], old[p : p + w * h * 2])

    def test_topology(self):
        for ed, row, data in each():
            self.assertEqual(M["sha"](data), row["rom_sha256"])
            before = graph(M["parent"](data, ed))
            after = graph(data)
            self.assertEqual(before["mapas"], 2048)
            self.assertEqual(set(before["triagem"]), set(after["triagem"]))
            self.assertEqual(len(after["triagem"]), 80)
            change = {
                k for k, v in before["triagem"].items() if v != after["triagem"][k]
            }
            self.assertEqual(change, {"0.30", "0.38"})
            for n, ends in [
                ("0.30", {"porta0", "1:0.3"}),
                ("0.38", {"2:0.37", "3:0.33"}),
            ]:
                self.assertTrue(before["triagem"][n]["sentido_unico"])
                self.assertFalse(after["triagem"][n]["sentido_unico"])
                self.assertTrue(
                    any(
                        ends.issubset(group)
                        for group in after["triagem"][n]["entradas"].values()
                    )
                )
            for n, x, y, old, new in M["ledges"]():
                self.assertEqual(block(data, n, x, y), new)

    def test_wall_used_only_by_terminal(self):
        for ed, row, data in each():

            def tiles(head):
                return pointer(data, pointer(data, pointer(data, head) + 20) + 12)

            wall = tiles(M["map_header"](data, 0x2508))
            uses = []
            for g, n, head in map_headers(data):
                if tiles(head) != wall:
                    continue
                w, h, p = M["terrain"](data, g, n)
                for i, word in enumerate(struct.unpack_from(f"<{w * h}H", data, p)):
                    if word & 1023 == 0x3ED:
                        uses.append((g, n, i % w, i // w))
            self.assertEqual(uses, [(37, 8, 5, 13)])
            self.assertEqual(
                struct.unpack_from("<4H", data, wall + (0x3ED - 640) * 16 + 8),
                (0xB365, 0xB352, 0xB365, 0xB353),
            )

    def test_controller_trips_and_saves(self):
        with ZipFile(PROOF / "campo.zip") as z:
            for ed, row in MANIFEST.items():

                def load(name):
                    return json.loads(z.read(f"{ed}/{name}.json"))

                def verify(record, sha):
                    self.assertEqual(record["rom"], sha)
                    for k, f in (("saves", "save_sha256"), ("imagens", "sha256")):
                        for item in record[k]:
                            raw = z.read(f"{ed}/" + item["arquivo"])
                            self.assertEqual(M["sha"](raw), item[f])

                for tag in (
                    "porta",
                    "ponta",
                    "surf",
                    "item",
                    "leste",
                    "norte",
                    "sul",
                    "mar",
                    "115",
                    "123a",
                    "123b",
                    "123c",
                    "123d",
                    "115-salto",
                    "123-salto",
                ):
                    case = load(tag)
                    before, after = case["antes"], case["depois"]
                    verify(before, row["parent_sha256"])
                    verify(after, row["rom_sha256"])
                    self.assertEqual(before["saves"][0]["save_sha256"], after["save"])
                    self.assertEqual(after["preparacoes"], [])
                    self.assertGreaterEqual(len(after["saves"]), 1)
                    if tag in ("ponta", "surf"):
                        self.assertEqual(before["saves"][0]["depois_continue"], [4, 15])
                        first = after["imagens"][0]
                        self.assertEqual(first["surf"], tag == "surf")
                        self.assertEqual(first["xy"], [4 if tag == "surf" else 5, 15])
                        self.assertEqual(
                            first["xy"], after["saves"][-1]["depois_continue"]
                        )
                    if tag in ("115", "123a", "123b", "123c", "123d"):
                        self.assertEqual(len(after["passos"]), 4)
                        self.assertEqual(
                            after["saves"][-1]["depois_continue"],
                            before["saves"][0]["depois_continue"],
                        )
                        self.assertTrue(
                            any(
                                frame["arquivo"].endswith("-bloqueio.png")
                                for frame in before["imagens"]
                            )
                        )
                    if tag.endswith("-salto"):
                        self.assertEqual(
                            before["passos"][0][1:], after["passos"][0][1:]
                        )
                for tag, size, last in [
                    ("rota115", 118, [27, 38]),
                    ("rota123", 298, [19, 39]),
                ]:
                    trip = load(tag)
                    verify(trip, row["rom_sha256"])
                    self.assertEqual(len(trip["passos"]), size)
                    self.assertEqual(len(trip["preparacoes"]), 1)
                    self.assertEqual(trip["saves"][1]["depois_continue"], last)
                    states = [(r[2], r[3], r[4]) for r in trip["passos"]]
                    states.insert(0, states[-1])
                    self.assertEqual(states, states[::-1])
                    self.assertFalse(any(s[2] for s in states))
