"""Memória temporária, posição e Continue nas divisas que trocam gráficos."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods/hoenn/gen1-4-passagem-segura"
EVIDENCE = ROOT / "Aqui/passagem-segura"
META = json.loads((MOD / "manifest.json").read_bytes())
BUILD = run_path(str(MOD / "montar.py"))

# Posições observadas por controle, independentes do gerador das fotos.
CASES = {
    "Sea472-Coast28": ("SN", [94, 72, 22, 13], [94, 84, 7, 0]),
    "Sea482-Coast28": ("LO", [94, 82, 14, 1], [94, 84, 0, 1]),
    "Sea040-Sea046": ("LO", [90, 40, 31, 9], [90, 46, 0, 1]),
    "Sea120-Sea124": ("LO", [91, 20, 2, 6], [91, 24, 0, 3]),
    "Sea440-Sea441": ("LO", [94, 40, 14, 1], [94, 41, 0, 1]),
    "Sea495-Coast01": ("SN", [94, 95, 1, 25], [95, 11, 0, 0]),
    "Sea000-Coast07": ("SN", [90, 0, 1, 5], [90, 2, 0, 0]),
    "Sea040-Coast23": ("SN", [90, 40, 9, 9], [90, 53, 0, 0]),
}
CONTROL = {"Sea495-Coast01", "Sea000-Coast07", "Sea040-Coast23"}
SAVED = {"Sea472-Coast28", "Sea120-Sea124", "Sea440-Sea441"}


class Passage(TestCase):
    def test_only_fallback_changes(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(ed=ed):
                current = rom_at_layer(ROOT, ed, MOD.name)
                prev = rom_at_layer(ROOT, ed, "gen1-4-curvas-surf")
                self.assertEqual(BUILD["parent"](current, ed), prev)
                self.assertEqual(BUILD["install"](prev, ed), current)
                code = current[0x46F340:0x46F340 + META["bytes"]]
                self.assertEqual(sha256(code).hexdigest(), META["codigo_sha256"])
                self.assertEqual(unpack_from("<I", current, 0x477FD0)[0], 0x0846F341)
                self.assertEqual(BUILD["patch"](prev, code), current)
                self.assertEqual(current[0x1A6F50:0x1A6F54], prev[0x1A6F50:0x1A6F54])

    def test_stress_and_continue(self):
        for ed in ("Normal", "Hard"):
            with ZipFile(EVIDENCE / (ed + ".zip")) as z:
                self.assertIsNone(z.testzip())
                for key, (dirs, start, end) in CASES.items():
                    for batch in ("base", "candidato", "retorno"):
                        if batch == "retorno" and key not in SAVED:
                            continue
                        with self.subTest(ed=ed, path=key, batch=batch):
                            doc = json.loads(z.read(f"{batch}/{key}.json"))
                            checksum = "parent_sha256" if batch == "base" else "rom_sha256"
                            self.assertEqual(doc["rom"], META[ed][checksum])
                            steps = doc["steps"]
                            self.assertEqual(steps[0], ["inicio", *start, True, True, 0])
                            if batch == "base" and key not in CONTROL:
                                self.assertEqual(doc["status"], "falha")
                                self.assertEqual([s[-1] for s in steps], [0, 1, 2, 3, 4, 5, 5])
                                self.assertNotEqual(steps[5][1:5], end)
                                self.assertNotEqual(steps[6][1:5], end)
                                continue
                            self.assertEqual(doc["status"], "ok")
                            expected = [steps[0]]
                            for i in range(30):
                                step = [dirs[i % 2], *(start if i % 2 else end), True, True, 0]
                                expected.append(step)
                                if batch == "retorno" and i in (4, 5):
                                    expected.append(["continue", *step[1:]])
                                    file = f"{key}-{i + 1}.sav"
                                    data = z.read("retorno/" + file)
                                    self.assertEqual(len(data), 131072)
                                    self.assertEqual(sha256(data).hexdigest(), doc["saves"][file])
                            self.assertEqual(steps, expected)
