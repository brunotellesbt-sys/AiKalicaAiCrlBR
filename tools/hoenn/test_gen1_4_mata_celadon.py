"""Câmera de Celadon. Separar a borda repetida da conexão real com o porto."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from runpy import run_path
import shutil
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn/gen1-4-mata-celadon"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/mata-celadon"
M = run_path(str(PACK / "montar.py"))
META = json.loads((PACK / "manifest.json").read_bytes())
EDITIONS = ("Normal", "Hard")


class MataCeladon(TestCase):
    def test_only_camera(self):
        code = (
            M["assemble"]()
            if all(shutil.which("arm-none-eabi-" + t) for t in ("as", "objcopy"))
            else None
        )
        for ed in EDITIONS:
            rom = rom_at_layer(ROOT, ed, PACK.name)
            old = rom_at_layer(ROOT, ed, "gen1-4-patio-celadon")
            self.assertEqual(M["parent"](rom, ed), old)
            self.assertEqual(M["install"](old, ed), rom)
            self.assertEqual(rom[0x15178A:0x15178E], M["call"](0x4F3580, 0x15178A))
            for a, b in [(0, 0x15178A), (0x15178E, 0x4F3580), (0x4F3600, len(old))]:
                self.assertEqual(rom[a:b], old[a:b])
            if code:
                self.assertEqual(M["patch"](old, ed, code), rom)
        self.assertEqual(META["arquivos"], [])

    def test_native_grid(self):
        report = json.loads((PROOF / "borda.json").read_bytes())
        for ed in EDITIONS:
            entry = report[ed]
            self.assertEqual(entry["roms"][PACK.name], META[ed]["rom_sha256"])
            self.assertEqual(
                entry["roms"]["gen1-4-patio-celadon"], META[ed]["parent_sha256"]
            )
            self.assertEqual(entry["consultas"], 75 * 54)
            self.assertTrue(entry["grade_identica"] and entry["mata_original"])
            self.assertEqual(entry["alteradas"], 413)
            self.assertEqual(entry["agua_anterior"], {"0x12b": 224, "0x1d9": 189})
            self.assertEqual(entry["borda"], 1098)
            self.assertEqual(
                entry["blocos_finais"],
                {"0x14": 275, "0x15": 292, "0x1c": 257, "0x1d": 274},
            )

    def test_resume_and_pixels(self):
        # Excluir a placa temporária no alto e a primeira coluna real do canal.
        cases = {
            "sul": (25, 37, (0, 120, 224, 160)),
            "canto": (4, 37, (0, 120, 240, 160)),
            "oeste": (4, 31, (0, 56, 48, 160)),
            "noroeste": (4, 2, (0, 40, 48, 160)),
        }
        with ZipFile(PROOF / "mgba.zip") as z:
            for ed in EDITIONS:
                log = json.loads(z.read(f"{ed}/prova.json"))
                self.assertEqual(log["rom"], META[ed]["rom_sha256"])
                self.assertEqual(log["origem"], META[ed]["parent_sha256"])
                self.assertEqual(log["casos"]["sul"]["ida"], [0x6009, 14, 1, 1])
                for name, (x, y, area) in cases.items():
                    case = log["casos"][name]
                    self.assertEqual(case["inicio"], [0x2506, x, y, 1])
                    self.assertEqual(case["inicio"], case["volta"])
                    self.assertEqual(case["passos"][-1][1:], case["inicio"])
                    key = name + "-continue"
                    self.assertEqual(
                        sha256(z.read(f"{ed}/{key}.sav")).hexdigest(),
                        case["saves"][key],
                    )
                    pixels = []
                    for suffix in ("", "-fase1", "-fase2", "-continue", "-antes"):
                        raw = z.read(f"{ed}/{name}{suffix}.png")
                        self.assertEqual(
                            sha256(raw).hexdigest(), case["telas"][name + suffix]
                        )
                        pixels.append(
                            Image.open(BytesIO(raw)).convert("RGB").crop(area).tobytes()
                        )
                    self.assertEqual(len(set(pixels[:4])), 1)
                    self.assertNotEqual(pixels[0], pixels[-1])
