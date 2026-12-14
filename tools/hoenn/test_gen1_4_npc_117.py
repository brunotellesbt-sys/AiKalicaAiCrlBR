"""Caso 13 do #234. Verifica a origem, as poses e as provas antes/depois no par integrado."""
import json
from pathlib import Path
import struct
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-npc-117"
PROOF = ROOT / "Aqui/alerta-visual-234/ia1"
sys.path.insert(0, str(MOD))
from quadros import AFTER, BEFORE, END, START, install, sha, transform, transpose
from gen1_4_downloads import CURRENT


def complete(sheet):
    if len(sheet) != 2560:
        return False
    for offset in range(0, 2560, 256):
        rows = set()
        for j, byte in enumerate(sheet[offset:offset + 256]):
            if byte:
                rows.add(j // 64 * 8 + j % 32 // 4)
        if not rows or min(rows) > 12 or max(rows) < 29 or len(rows) < 19:
            return False
    return True


class SharedFrames(unittest.TestCase):
    def test_downloads(self):
        manifest = json.loads((MOD / "manifest.json").read_bytes())
        for ed, row in manifest.items():
            game = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            sheet = game[START:END]
            self.assertEqual(sha(sheet), AFTER)
            self.assertTrue(complete(sheet))
            old = transpose(sheet, 4, 10)
            self.assertEqual(sha(old), BEFORE)
            self.assertFalse(complete(old))
            for n in range(10):
                corrupt = bytearray(sheet)
                corrupt[256*n:256*n+256] = old[512:768]
                self.assertFalse(complete(corrupt))
            with self.assertRaises(ValueError):
                transform(game)
            if ROOT / CURRENT == MOD / "manifest.json":
                parent = game[:START] + old + game[END:]
                self.assertEqual(sha(parent), row["parent_sha256"])
                self.assertEqual(install(parent, ed), game)
                broken = bytearray(parent)
                broken[0x56C168] ^= 1
                with self.assertRaises(ValueError):
                    transform(broken)

    def test_replays(self):
        manifest = json.loads((MOD / "manifest.json").read_bytes())
        for ed, row in manifest.items():
            data = (ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()
            sheet = data[START:END]
            cases = set()
            with ZipFile(PROOF / f"{ed}.zip") as z:
                old = json.loads(z.read("antes/data.json"))
                fixed = json.loads(z.read("depois/data.json"))
                saves = json.loads(z.read("retorno/saves.json"))
                self.assertEqual(old["rom"], row["parent_sha256"])
                self.assertEqual(fixed["rom"], row["rom_sha256"])
                self.assertEqual(old["seed"], fixed["seed"])
                self.assertEqual(old["cases"].keys(), fixed["cases"].keys())
                self.assertEqual(saves.keys(), fixed["cases"].keys())
                self.assertEqual(len(saves), 17)
                for key, case in fixed["cases"].items():
                    cases.add(key.rsplit("-", 1)[0])
                    views = case["visits"]
                    first = old["cases"][key]["visits"]
                    self.assertEqual(first["save"], saves[key]["save"])
                    self.assertEqual(saves[key]["first"]["player"], first["continue"]["player"])
                    self.assertEqual(saves[key]["first"]["player"], saves[key]["last"]["player"])
                    for label, group in (("antes", first), ("depois", views)):
                        self.assertEqual(sha(z.read(f"{label}/{key}.sav")), group["save"])
                        self.assertEqual(group["leste"]["player"], group["continue"]["player"])
                        self.assertEqual(group["leste"]["player"][0] - group["oeste"]["player"][0], 2)
                        self.assertEqual(group["volta"]["player"], case["camera"]["player"])
                        for stage in ("oeste", "leste", "volta", "continue", "interacao"):
                            self.assertEqual(z.read(f"{label}/{key}-{stage}.png")[16:24], struct.pack(">II", 240, 160))
                    self.assertEqual(views["interacao"]["pose"], 0)
                    self.assertNotEqual(views["interacao"]["sha256"], first["interacao"]["sha256"])
                    for obs in (case["camera"], views["oeste"], views["leste"], views["continue"],
                                views["volta"], views["interacao"], saves[key]["first"], saves[key]["last"]):
                        i = obs["pose"] * 256
                        self.assertEqual(obs["sha256"], sha(sheet[i:i + 256]))
                self.assertEqual(len(cases), 12)
                for name in cases:
                    self.assertEqual(z.read(f"antes/terreno-{name}.png"), z.read(f"depois/terreno-{name}.png"))
                duels = json.loads(z.read("retorno/encontros.json"))
                for key, trainer in (("5", 925), ("3", 926)):
                    self.assertEqual(duels[key]["trainer"], trainer)
                    self.assertEqual(duels[key]["last"]["sha256"], sha(sheet[512:768]))


if __name__ == "__main__":
    unittest.main()
