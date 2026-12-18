"""Regressões sem carregar saves. Verificar as duas etapas e o projeto editável."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import iter_unpack, unpack_from
from unittest import TestCase
from zipfile import ZipFile

from build_gen1_4_good_rod import map_header, pointer
from gen1_4_downloads import rom_at_layer

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "mods/hoenn"
BASE = PACK / "gen1-4-sem-bases"
FLAT = PACK / "gen1-4-sem-ledges"
PROOF = ROOT / "Aqui/ia5-camaras-e-treino/sem-bases/mgba.zip"


def events(data, key):
    events = pointer(data, map_header(data, key) + 4)
    if not data[events + 3]:
        return []
    start = pointer(data, events + 16)
    return [data[p : p + 12] for p in range(start, start + 12 * data[events + 3], 12)]


class Terreno(TestCase):
    def test_pair(self):
        bases = run_path(str(BASE / "montar.py"))
        flat = run_path(str(FLAT / "montar.py"))
        encode = run_path(str(BASE / "conteudo.py"))["encode"]
        with ZipFile(PROOF) as z:
            for ed in ("Normal", "Hard"):
                current = rom_at_layer(ROOT, ed, FLAT.name)
                middle = flat["parent"](current, ed)
                old = bases["parent"](middle, ed)
                self.assertEqual(bases["install"](old, ed), middle)
                self.assertEqual(flat["install"](middle, ed), current)
                retired = 0
                for key in (25, 26, 28, 29, 30, 31, 33, 34, 35, 36, 38, 40, 42):
                    before = events(old, key)
                    after = events(current, key)
                    self.assertEqual(after, [e for e in before if e[5] != 8])
                    retired += len(before) - len(after)
                self.assertEqual(retired, 75)
                for i in range(61):
                    key = 0x1900 + i
                    self.assertEqual(
                        map_header(current, key), map_header(old, 0 if i < 24 else key)
                    )
                for name in ("SECRET BASE", "DECORATION"):
                    self.assertNotIn(encode(name)[:-1], current)
                self.assertEqual(current[0xAAA000:0xAAA003], bytes([0, 1, 3]))
                for addr, delta in ((0x17B1C8, 0), (0x17AD4C, 4)):
                    self.assertEqual(
                        current[addr : addr + 4],
                        bases["call"](bases["CODE"] + delta, addr),
                    )
                steps = json.loads(z.read(f"final/{ed}/passos.json"))
                self.assertEqual(steps["rom"], sha256(current).hexdigest())
                for j in (0, 4, 8):
                    self.assertEqual(
                        [
                            v[3] - steps["passos"][j + 3][3]
                            for v in steps["passos"][j : j + 4]
                        ],
                        [1, 2, 1, 0],
                    )
                for key, digest in (steps["telas"] | steps["atlas"]["telas"]).items():
                    self.assertEqual(
                        sha256(z.read(f"final/{ed}/{key}.png")).hexdigest(), digest
                    )
                first = json.loads(z.read(f"bases/{ed}/prova.json"))
                self.assertEqual(first["rom"], sha256(middle).hexdigest())
                self.assertEqual(first["origem"], sha256(old).hexdigest())
                self.assertEqual(
                    first["anterior"]["telas"]["erro-anterior"],
                    "550ddd50aa37b748e5ab0f69c2bbc8887b1af4c8ea52f1e770391fdfd293cb78",
                )
                for mode in range(4):
                    base = pointer(current, 0x121EEA0 + mode * 4)
                    for floor in range(4):
                        p = base + 952 * (floor + 1) - 292
                        for i, tile in enumerate(middle[p : p + 256]):
                            if 56 <= middle[0x110CE1C + tile * 2] <= 63:
                                self.assertIn(current[p + i], (0x3B, 0xBB))
                                mask = unpack_from(
                                    "<H", current, p + 256 + 2 * (i // 16)
                                )[0]
                                self.assertFalse(mask & (1 << (15 - i % 16)))

    def test_project(self):
        with ZipFile(ROOT / "Porymap/Journey-Gen1-4.zip") as z:
            self.assertIn(b"enable_event_secret_base=0", z.read("porymap.project.cfg"))
            self.assertEqual(
                len(json.loads(z.read("data/maps/map_groups.json"))["gMapGroup_J25"]),
                37,
            )
            for path in z.namelist():
                if path.endswith("metatile_attributes.bin"):
                    self.assertFalse(
                        any(
                            56 <= v & 255 <= 63
                            for (v,) in iter_unpack("<I", z.read(path))
                        ),
                        path,
                    )
                if path.endswith("/map.json"):
                    self.assertNotIn(b'"secret_base"', z.read(path), path)
