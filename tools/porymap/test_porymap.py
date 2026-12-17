"""Controles sem ler mapas da campanha. Os dois formatos usam grades artificiais."""

import unittest
from hashlib import sha256
from pathlib import Path
from struct import pack, pack_into
from tempfile import TemporaryDirectory
from unittest.mock import patch

import mapa
from PIL import Image
from projeto import GRID, demo

BASE = 0x08000000


def sample(frlg):
    data = bytearray(70000)
    cut = 640 if frlg else 512
    pack_into("<I", data, 4, BASE + 40)
    pack_into(
        "<6I3B",
        data,
        40,
        12,
        10,
        BASE + 100,
        BASE + 200,
        BASE + 500,
        BASE + 600,
        frlg,
        2,
        2,
    )
    pack_into("<120H", data, 200, *([0x3002] * 119), 0x3400 + cut)
    for slot in (500, 600):
        pack_into(
            "<4I", data, slot + 4, BASE + 1000, BASE + 30000, BASE + 32000, BASE + 33000
        )
    data[1000] = 0x62
    return data


class Projects(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_do_not_replace_work(self):
        demo(self.root / "demo")
        with self.assertRaises(FileExistsError):
            demo(self.root / "demo")

    def test_banks_and_grid(self):
        for frlg in (False, True):
            data = sample(frlg)
            out = self.root / str(frlg)
            self.assertEqual(mapa.prepare(out, data, 40), [3, 1])
            bank = out / "data/tilesets/primary/base"
            self.assertEqual((out / GRID).read_bytes(), data[200:440])
            self.assertEqual(
                len((bank / "metatile_attributes.bin").read_bytes()), 12 if frlg else 6
            )
            with Image.open(bank / "tiles.png") as img:
                self.assertEqual([img.getpixel((x, 0)) for x in (0, 1)], [2, 6])
                self.assertEqual(img.size, (128, 320 if frlg else 256))

    def test_lz_and_invalid_distance(self):
        self.assertEqual(
            mapa.unpack_tiles(bytes.fromhex("10 20 00 00 60 33 f0 00 a0 00"), 0),
            bytes([0x33]) * 32,
        )
        with self.assertRaises(ValueError):
            mapa.unpack_tiles(bytes.fromhex("10 20 00 00 80 00 00"), 0)

    def test_collision_change(self):
        before = pack("<2H", 0x3002, 0x3001)
        after = pack("<2H", 0x3002, 0x3401)
        self.assertEqual(
            list(mapa.edits(before, after, 2, 512, [3, 1])),
            [{"x": 1, "y": 0, "antes": 0x3001, "depois": 0x3401}],
        )
        for bad in [b"", pack("<2H", 0x3002, 0x3201)]:
            with self.assertRaises(ValueError):
                list(mapa.edits(before, bad, 2, 512, [3, 1]))

    def test_shared_and_divergent(self):
        roms = self.root / "roms"
        roms.mkdir()
        normal = sample(False)
        hard = normal.copy()
        hard[200] = 1
        lines = []
        for ed, data in (("Normal", normal), ("Hard", hard)):
            name = f"Pokemon-Journey-Gen1-4-{ed}.gba"
            (roms / name).write_bytes(data)
            lines.append(f"{sha256(data).hexdigest()}  {name}")
        (roms / "SHA256SUMS").write_text("\n".join(lines))
        with (
            patch.object(mapa, "ROOT", self.root),
            patch.object(mapa, "map_headers") as headers,
        ):
            headers.return_value = [(0, 0, 4)]
            with self.assertRaisesRegex(ValueError, "divergem"):
                mapa.pair("0.0")
            headers.return_value = [(0, 0, 4), (0, 1, 4)]
            with self.assertRaisesRegex(ValueError, "compartilhada"):
                mapa.pair("0.0")
            (roms / "SHA256SUMS").write_text("")
            with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
                mapa.pair("0.0")


class Editor(unittest.TestCase):
    def test_edit_and_reopen(self):
        import json

        from editar import edit
        from projeto import HERE

        with TemporaryDirectory() as name:
            root = Path(name)
            original, edited = root / "original", root / "editado"
            demo(original)
            changes = json.loads((HERE / "exemplo.json").read_bytes())["alteracoes"]
            edit(original, edited, changes)
            self.assertEqual(
                list(
                    mapa.edits(
                        (original / GRID).read_bytes(),
                        (edited / GRID).read_bytes(),
                        12,
                        512,
                        [4, 4],
                    )
                ),
                changes,
            )
            with self.assertRaises(ValueError):
                edit(edited, root / "repetido", changes)
            edit(
                edited,
                root / "volta",
                [{**changes[0], "antes": 0x4403, "depois": 0x3002}],
            )
            self.assertEqual(
                (original / GRID).read_bytes(), (root / "volta" / GRID).read_bytes()
            )

    def test_two_banks_in_editor(self):
        from testar import execute

        for frlg in (False, True):
            with TemporaryDirectory() as name:
                root = Path(name)
                project = root / "mapa"
                mapa.prepare(project, sample(frlg), 40)
                (project / "porymap.user.cfg").write_text(
                    "recent_map_or_layout=Oficina\nuse_encounter_json=0\ncustom_scripts=banco.js:1\n"
                )
                key = 640 if frlg else 512
                (project / "banco.js").write_text(f"""
export function onMapOpened(name) {{
    if (map.getBlock(11,9).metatileId === {key} && map.getBlock(0,0).rawValue === 0x3002)
        utility.log("BANCO_OK {key}");
}}
""")
                execute("porymap", root, project, f"BANCO_OK {key}")
