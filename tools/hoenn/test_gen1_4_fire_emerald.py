"""Abertura, responsáveis e baterias da Gen 1–4 Normal e Hard."""

import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile
from gen1_4_downloads import rom_at_layer
from build_gen1_4_good_rod import address, sha

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-fire-emerald"
M = run_path(str(PACK / "montar.py"))


class FireEmerald(TestCase):
    def test_build(self):
        for ed in ("Normal", "Hard"):
            rom = rom_at_layer(ROOT, ed, PACK.name)
            old = M["parent"](rom, ed)
            self.assertEqual(rom, M["prepare"](old, ed))
            self.assertEqual(rom, M["install"](old, ed))
            self.assertEqual(rom[0x225DEC:0x225DF0], address(M["TITLE"] + 1))
            self.assertEqual(rom[0x225398:0x22539A], bytes.fromhex("c046"))
            self.assertEqual(rom[0x3E887A:0x3E8881], bytes.fromhex("28 10 00 97 00 6b 02"))
            self.assertEqual(rom[0x4EA0AC:0x4EA0B1], b"\x04" + address(0x4EA03E))
            slots = list(M["extra_fathers"](rom))
            self.assertEqual(len(slots), 20)
            for i, (home, slot) in enumerate(slots):
                offset = 0x472600 + 16 * i
                self.assertEqual(rom[slot : slot + 4], address(offset))
                self.assertEqual(
                    rom[offset : offset + 16],
                    bytes.fromhex("21 f7 40")
                    + bytes([home, 0, 6, 1])
                    + address(0x4EA0AA)
                    + b"\x05"
                    + address(0x4EA0E7),
                )

    def test_all_houses(self):
        with ZipFile(PACK / "provas.zip") as z:
            for ed in ("Normal", "Hard"):
                digest = sha(rom_at_layer(ROOT, ed, PACK.name))
                proof = json.loads(z.read(ed + "/casas.json"))
                self.assertEqual(proof["sha256"], digest)
                seen = set()
                for home, stage, npc, _, _, rods, flags in proof["cases"]:
                    self.assertNotIn((home, stage), seen)
                    seen.add((home, stage))
                    gift = stage in ("entrega", "repetir")
                    self.assertEqual(rods, [1] if gift else [])
                    self.assertEqual(flags, [gift, gift])
                    if gift:
                        self.assertEqual(npc == 1, home == 17)
                for home in range(1, 32):
                    for step in ("antes", "entrega", "repetir"):
                        self.assertIn((home, step), seen)
                    if home != 17:
                        self.assertIn((home, "mae"), seen)
                labs = json.loads(z.read(ed + "/laboratorios.json"))
                for city in ("Pallet", "Littleroot"):
                    for n, lab in enumerate(labs[city]):
                        self.assertEqual(lab["rom"], digest)
                        self.assertEqual(lab["before"], [1] * n)
                        for _, rods, _stage in lab["trace"]:
                            self.assertEqual(rods, lab["before"])
                        self.assertEqual(len(lab["talks"]), 2)

    def test_new_game_continue(self):
        with ZipFile(PACK / "provas.zip") as z:
            for ed in ("Normal", "Hard"):
                digest = sha(rom_at_layer(ROOT, ed, PACK.name))
                for path in ["2/RED", "2/BRENDAN", "10/MAY", "18/RED", "18/LEAF"]:
                    prefix = f"{ed}/{path}/"
                    report = json.loads(z.read(prefix + "registro.json"))
                    self.assertEqual(report["rom"], digest)
                    self.assertEqual(report["save"], sha(z.read(prefix + "jogo.sav")))
                    self.assertIn([2, 4], report["keys"])
                    self.assertEqual(z.read(prefix + "select.png"), (PACK / "tela.png").read_bytes())
                    stages = report["steps"]
                    self.assertEqual(stages["professor"]["rods"], [])
                    self.assertFalse(any(stages["professor"]["flags"]))
                    self.assertNotEqual(stages["professor"]["pos"], stages["pai"]["pos"])
                    self.assertEqual(stages["pai"]["rods"], [1])
                    self.assertTrue(all(stages["pai"]["flags"]))
                    self.assertEqual(stages["pai"], stages["save"])
                    self.assertEqual(stages["save"], stages["continue"])
