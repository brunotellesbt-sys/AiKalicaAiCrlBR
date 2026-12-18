"""O menu, as duas bolsas e o presente nas partidas novas da Gen 1–4."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-abertura"
PROOF = ROOT / "Aqui/alerta-visual-234/ia1/abertura/aberturas.zip"
META = json.loads((PACK / "manifest.json").read_bytes())
M = run_path(str(PACK / "montar.py"))
NAMES = ("RED", "LEAF", "BRENDAN", "MAY")


def word(raw, pos):
    return unpack_from("<H", raw, pos)[0]


class Abertura(TestCase):
    def test_assembly_and_bag(self):
        for ed in META:
            base = rom_at_layer(ROOT, ed, "gen1-4-mata-celadon")
            rom = rom_at_layer(ROOT, ed, PACK.name)
            self.assertEqual(M["prepare"](base, ed), rom)
            self.assertEqual(M["install"](base, ed), rom)
            self.assertEqual(M["parent"](rom, ed), base)
            self.assertEqual(rom[0x56EC58:0x56EC5C], rom[0x56E7C8:0x56E7CC])
            self.assertEqual(rom[0x108A338], 2)
            # A pergunta e o nome continuam no código original do professor.
            self.assertEqual(rom[0x18C700:0x18F500], base[0x18C700:0x18F500])
        with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as z:
            self.assertEqual(
                z.read("graphics/object_events/J389.png"), z.read("graphics/object_events/J97.png")
            )

    def test_24_saves(self):
        with ZipFile(PROOF) as z:
            for ed, meta in META.items():
                for home in (2, 10, 18):
                    for hero, name in enumerate(NAMES, 1):
                        folder = f"{ed}/{home}/{name}/"
                        row = json.loads(z.read(folder + "registro.json"))
                        self.assertEqual(row["rom"], meta["rom_sha256"])
                        stages = row["steps"]
                        answer = stages["selecao"]
                        gender = (hero - 1) % 2
                        self.assertEqual(answer["gender"], gender)
                        self.assertEqual(answer["options"], list(NAMES[gender::2]))
                        self.assertEqual(answer["rods"], [])
                        self.assertNotEqual(stages["presente"]["pos"], stages["pai"]["pos"])
                        for key in ("presente", "pai", "save", "continue"):
                            s = stages[key]
                            self.assertEqual(
                                (s["gender"], s["hero"], s["home"]), (gender, hero, home)
                            )
                            self.assertEqual(s["name"], answer["name"])
                            self.assertEqual(s["rods"], [1])
                            self.assertEqual(s["flags"], [True, True])
                        self.assertEqual(stages["save"], stages["continue"])
                        # Reler a bateria nativa, inclusive a quantidade cifrada do item.
                        raw = z.read(folder + "jogo.sav")
                        self.assertEqual(sha256(raw).hexdigest(), row["save"])
                        sectors = {
                            word(raw, i + 0xFF4): raw[i : i + 3968]
                            for i in range(0, 30 * 4096, 4096)
                        }
                        opts = sectors[0]
                        save = b"".join(sectors[i] for i in (1, 2, 3))
                        self.assertEqual(opts[16], gender)
                        self.assertEqual(opts[152:154], bytes([hero, hero ^ 0xA5]))
                        self.assertEqual(opts[:8].split(b"\xff")[0].hex(), answer["name"])
                        self.assertEqual(word(save, 8600 + 2 * 0xF7), home)
                        mask = word(opts, 0xB4)
                        self.assertEqual(
                            [
                                word(save, i + 2) ^ mask
                                for i in range(0xF10, 0x1090, 4)
                                if word(save, i) == 710
                            ],
                            [1],
                        )

    def test_lab_events(self):
        with ZipFile(PROOF) as z:
            for ed, meta in META.items():
                tests = json.loads(z.read(ed + "/laboratorios.json"))
                for scene, entry in (("Pallet", 0x083525B4), ("Littleroot", 0x082B39D8)):
                    fresh, old = tests[scene]
                    self.assertEqual(fresh["before"], [])
                    self.assertEqual(old["before"], [1])
                    for case in (fresh, old):
                        self.assertEqual(case["entry"], hex(entry))
                        self.assertEqual(case["rom"], meta["rom_sha256"])
                        self.assertEqual(case["trace"][-1], ["0x0", [1], 3])
