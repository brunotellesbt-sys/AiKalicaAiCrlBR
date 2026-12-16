"""Contrato do braço norte de Lavender Port e retomadas reais nas duas edições."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import struct
import unittest
from zipfile import ZipFile

from gen1_4_downloads import CURRENT
from test_lavender_save_migration import latest_save_block

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-lavender-norte"
PROOF = ROOT / "Aqui/provas-gen1-4/ia4/lavender-norte"
M = run_path(str(PACK / "montar.py"))
MANIFEST = json.loads((PACK / "manifest.json").read_bytes())
PREVIOUS = json.loads((PACK.parent / "gen1-4-fallarbor/manifest.json").read_bytes())
WATER, DECK = 0x112B, 0x32F3
PORT, COAST = [76, 17], [90, 2]


def digest(data):
    return sha256(data).hexdigest()


class NorthPier(unittest.TestCase):
    def test_exact_cut_and_rebuild(self):
        self.assertEqual(set(MANIFEST), {"Normal", "Hard"})
        for ed, row in MANIFEST.items():
            with self.subTest(edition=ed):
                self.assertEqual(row["parent_sha256"], PREVIOUS[ed]["rom_sha256"])
                self.assertEqual(
                    row["bps_sha256"], digest((PACK / f"{ed}.bps").read_bytes())
                )
                rom = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
                grid = M["grid"](rom)
                for y in range(28):
                    word = WATER if y < 14 else DECK
                    self.assertEqual(
                        struct.unpack_from("<3H", rom, grid + 128 * y + 8), (word,) * 3
                    )
                self.assertEqual(
                    struct.unpack_from("<9H", rom, grid + 128 * 28), (DECK,) * 9
                )
                if ROOT / CURRENT != PACK / "manifest.json":
                    continue  # Later stages can relocate the hook or change other maps.
                self.assertEqual(digest(rom), row["rom_sha256"])
                hook, entry, limit = M["HOOK"], M["ENTRY"], M["LIMIT"]
                self.assertEqual(rom[hook : hook + 4], M["call"](entry))
                self.assertEqual(
                    digest(rom[entry : entry + row["code_size"]]), row["code_sha256"]
                )
                # Restore only the 42 cells, call site and reserved block.
                parent = bytearray(rom)
                for y in range(14):
                    struct.pack_into(
                        "<3H", parent, grid + 128 * y + 8, DECK, DECK, DECK
                    )
                parent[hook : hook + 4] = M["call"](M["PREVIOUS"])
                parent[entry:limit] = bytes(limit - entry)
                self.assertEqual(digest(parent), row["parent_sha256"])
                self.assertEqual(M["install"](bytes(parent), ed), rom)
                with self.assertRaises(ValueError):
                    M["install"](rom, ed)
                parent[entry] = 1
                with self.assertRaisesRegex(ValueError, "Reserva"):
                    M["attach"](parent, rom[entry : entry + row["code_size"]])

    def test_old_foot_new_surf_and_neighbour(self):
        expected = {
            "fim": (PORT, 4, 0, False),
            "teste": (PORT, 4, 2, False),
            "meio": (PORT, 5, 7, False),
            "borda": (PORT, 6, 13, False),
            "madeira": (PORT, 5, 14, False),
            "surf": (PORT, 3, 8, True),
            "leste": (PORT, 7, 1, True),
            "norte": (COAST, 4, 7, True),
        }
        with ZipFile(PROOF / "provas.zip") as z:
            for ed, row in MANIFEST.items():
                data = json.loads(z.read(f"{ed}/resultado.json"))
                self.assertEqual(
                    (data["rom"], data["parent"]),
                    (row["rom_sha256"], row["parent_sha256"]),
                )
                for name, sha in data["files"].items():
                    self.assertEqual(digest(z.read(f"{ed}/{name}")), sha)
                self.assertEqual(set(data["cases"]), set(expected))

                def check(name, xy, room, water):
                    block = latest_save_block(z.read(f"{ed}/{name}.sav"))
                    self.assertEqual(
                        list(struct.unpack_from("<hhBB", block)), xy + room
                    )
                    self.assertEqual(
                        struct.unpack_from("<H", block, 0x34 + 2 * (7 * 15 + 7))[0],
                        WATER if water else DECK,
                    )
                    self.assertEqual(
                        struct.unpack_from("<H", block, 0x2198 + 2 * 0xDC)[0], 13
                    )
                    return block[0x1E30:0x2198]

                for name, (room, x, y, wet) in expected.items():
                    with self.subTest(edition=ed, case=name):
                        new = [x, y if wet else 14]
                        self.assertEqual(
                            data["cases"][name],
                            dict(
                                room=room, old=[x, y], loaded=new, again=new, water=wet
                            ),
                        )
                        self.assertEqual(
                            check(name + "-antigo", [x, y], room, wet),
                            check(name + "-novo", new, room, wet),
                        )
                for x in (4, 5, 6):
                    check(f"{x}-mar", [x, 2], PORT, True)
                    self.assertEqual(
                        data["lanes"][str(x)], dict(walk=14, surf=[x, 2], back=[x, 28])
                    )
                check("divisa", [5, 7], COAST, True)
