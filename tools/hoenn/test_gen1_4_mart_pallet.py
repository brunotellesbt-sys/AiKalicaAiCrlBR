"""Conferir a loja, o acesso, os saves e a montagem nas duas edições."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import pack_into, unpack_from
import sys
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-mart-pallet"
PROOF = ROOT / "Aqui/provas-ia2-gen1-4/mart-pallet"
sys.path.insert(0, str(ROOT / "tools/porymap"))
from campanha import Campaign, pointer

build = run_path(str(MOD / "montar.py"))
refresh = run_path(str(MOD.parent / "gen1-4-saidas-surf/montar.py"))["refresh_view"]
TOWN, SHOP = (37, 0), (96, 13)


class PalletMart(TestCase):
    def test_only_pallet(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                rom = rom_at_layer(ROOT, ed, MOD.name)
                base = build["parent"](rom, ed)
                self.assertEqual(build["install"](base, ed), rom)
                before, after = Campaign(base), Campaign(rom)
                self.assertEqual(after.headers.keys() - before.headers.keys(), {SHOP})
                self.assertEqual(after.lids[SHOP], 450)
                town = after.map(TOWN)
                entry = town["warp_events"].pop()
                self.assertEqual(town, before.map(TOWN))
                self.assertEqual(
                    (entry["x"], entry["y"], entry["dest_map"], entry["dest_warp_id"]),
                    (4, 21, after.ids[SHOP], "0"),
                )
                interior = after.map(SHOP)
                self.assertEqual(
                    interior["region_map_section"], town["region_map_section"]
                )
                (exit_warp,) = interior["warp_events"]
                self.assertEqual(
                    (
                        exit_warp["x"],
                        exit_warp["y"],
                        exit_warp["dest_map"],
                        exit_warp["dest_warp_id"],
                    ),
                    (4, 7, after.ids[TOWN], "4"),
                )
                clerk, customer = interior["object_events"]
                self.assertEqual(
                    (clerk["x"], clerk["y"], clerk["script"], clerk["flag"]),
                    (2, 3, "JourneyScript_08356704", "FLAG_0"),
                )
                self.assertGreaterEqual(customer["x"], 7)
                # Reconstituir byte a byte sem tocar em mapas ou recursos compartilhados.
                expected = bytearray(build["add_shop"](before))
                rows = build["cells"](before)
                self.assertEqual(len(rows), 26)
                start = pointer(base, before.layouts[481] + 12)
                for x, y, old, new in rows:
                    self.assertTrue(2 <= x <= 6 and 18 <= y <= 23)
                    if new & 0xC00:
                        self.assertTrue(old & 0xC00, (x, y))
                    pack_into("<H", expected, start + 2 * (26 * y + x), new)
                refresh(expected, {TOWN: rows}, before, source=0x520000)
                self.assertEqual(sha256(expected).digest(), sha256(rom).digest())
                for x, y in [(6, y) for y in range(16, 24)] + [(4, 22), (5, 22)]:
                    tile = unpack_from("<H", rom, start + 2 * (26 * y + x))[0]
                    self.assertEqual(tile & 0xFC00, 0x3000, (x, y))

    def test_purchase_and_continue(self):
        manifest = json.loads((MOD / "manifest.json").read_bytes())
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed), ZipFile(PROOF / f"{ed}.zip") as z:
                p = json.loads(z.read("campo.json"))
                self.assertEqual(p["antes"], manifest[ed]["parent_sha256"])
                self.assertEqual(p["depois"], manifest[ed]["rom_sha256"])
                self.assertEqual(
                    p["compra"], dict(item=28, saldo=[3000, 2800], quantidade=[0, 1])
                )
                self.assertEqual(p["retorno"], [37, 0, 6, 16])
                self.assertEqual(
                    p["itens"], [1, 28, 43, 44, 47, 45, 120, 114, 115, 116]
                )
                for name, key in [("pallet", "antigo"), ("mart", "loja")]:
                    self.assertEqual(sha256(z.read(f"{name}.sav")).hexdigest(), p[key])
                self.assertNotEqual(z.read("antes.png"), z.read("depois.png"))
                for x in (3, 4, 5):
                    self.assertIn(f"saida-{x}.png", z.namelist())
