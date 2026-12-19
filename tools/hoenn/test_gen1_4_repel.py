"""Conferir as listas reais, os preços e a renovação em Normal e Hard."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from shutil import which
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-repel"
M = run_path(str(PACK / "montar.py"))
PRICES = {114: 200, 115: 350, 116: 450}


class Repel(TestCase):
    def test_shops(self):
        for edition in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, edition, PACK.name)
            old = M["parent"](rom, edition)
            self.assertEqual(
                sha256(old).hexdigest(), json.loads(M["PARENT"].read_bytes())[edition]["rom_sha256"]
            )
            self.assertEqual(M["install"](old, edition), rom)
            if which("arm-none-eabi-as") and which("arm-none-eabi-objcopy"):
                self.assertEqual(M["prepare"](old, edition, M["compile_hook"]()), rom)
            for item, price in PRICES.items():
                pos = M["BASE"] + item * 48
                self.assertEqual(unpack_from("<I", old, pos)[0], price * 2)
                self.assertEqual(unpack_from("<I", rom, pos)[0], price)
                self.assertEqual(rom[pos + 4 : pos + 48], old[pos + 4 : pos + 48])
                self.assertEqual(rom[pos + 44 : pos + 48], bytes(4))
            positions = set()
            for ref, previous, name, items in M["shops"]():
                positions.add(ref)
                self.assertEqual(rom[ref - 1], 0x86, name)
                self.assertEqual(old[ref : ref + 4], M["address"](previous))
                self.assertEqual(unpack_from(f"<{len(items)+1}H", old, previous), (*items, 0))
                address = unpack_from("<I", rom, ref)[0] - 0x08000000
                self.assertEqual(address % 4, 0)
                other = [n for n in items if n not in PRICES]
                stock = unpack_from(f"<{len(other)+4}H", rom, address)
                self.assertEqual([n for n in stock if n in PRICES], list(PRICES), name)
                self.assertEqual([n for n in stock if n not in PRICES], other + [0], name)
            self.assertEqual(len(positions), 39)
            self.assertEqual(rom[0x24C9C4:0x24C9C8], M["address"](0x472040))
            prompt = M["prompt"](0x472040)
            self.assertEqual(rom[0x472040 : 0x472040 + len(prompt)], prompt)
            self.assertIn(M["address"](0x3BD351), prompt)
            self.assertEqual(rom[0x3BD253:0x3BD3A4], old[0x3BD253:0x3BD3A4])
            self.assertEqual(rom[0x8AA19C:0x9098B4], old[0x8AA19C:0x9098B4])

    def test_controls(self):
        with ZipFile(PACK / "provas.zip") as z:
            for edition in ("Normal", "Hard"):
                log = json.loads(z.read(edition + "/resultado.json"))
                self.assertEqual(
                    log["rom"], json.loads((PACK / "manifest.json").read_bytes())[edition]["rom_sha256"]
                )
                self.assertEqual(log["insignias"], 0)
                self.assertEqual(log["isca"], 1)
                self.assertEqual(set(log["lojas"]), {"2.4", "39.3", "40.3"})
                for shop in log["lojas"].values():
                    self.assertEqual([q["item"] for q in shop["compras"]], list(PRICES))
                    for purchase in shop["compras"]:
                        item = purchase["item"]
                        before, after = purchase["saldo"]
                        self.assertEqual(before - after, PRICES[item])
                        a, b = purchase["quantidade"]
                        self.assertEqual(b, a + 1)
                for item, duration in [(114, 100), (115, 200), (116, 250)]:
                    row = log["itens"][str(item)]
                    self.assertEqual(row["passos"], duration)
                    for answer in ("yes", "yes2", "no", "b", "empty"):
                        before, after, left = row[answer]
                        want = before.copy()
                        if answer.startswith("yes"):
                            want[item - 114] -= 1
                        self.assertEqual(want, after)
                        self.assertEqual(left, duration if answer.startswith("yes") else 0)
                    self.assertEqual(row["empty"][0][item - 114], 0)
                data = z.read(edition + "/super.sav")
                self.assertEqual(len(data), 131072)
                self.assertEqual(sha256(data).hexdigest(), log["itens"]["115"]["save"])
