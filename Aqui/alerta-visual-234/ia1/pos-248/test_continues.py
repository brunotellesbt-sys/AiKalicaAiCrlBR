"""Controles negativos em memória para os registros do mGBA."""
import json
import unittest
from zipfile import ZipFile

import conferir as audit


class TestContinues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = audit.ROOT / "mods/hoenn/gen1-4-plantas/manifest.json"
        cls.gyms = json.loads(cls.base.read_bytes())
        with ZipFile(audit.HERE / "registros.zip") as archive:
            cls.data = {key: archive.read(key) for key in archive.namelist()}

    def read(self, name):
        if name == self.key:
            return json.dumps(self.changed)
        return self.data[name]

    def test_reject(self):
        for ed in ("Normal", "Hard"):
            entry = self.gyms[ed]
            final = (audit.ROOT / "roms" / f"Pokemon-Journey-Gen1-4-{ed}.gba").read_bytes()

            def check():
                audit.check_batteries(self, ed, entry["parent_sha256"], entry["rom_sha256"], final)

            self.key = None
            check()
            for name, path, value in (
                ("ginasios", (3, "landing"), [0, 0]),
                ("retomadas", ("cases", "pe-7/continue", "first", "mode"), 1),
                ("retomadas", ("cases", "terra-9/continue", "after", "mode"), 8),
                ("retomadas", ("cases", "terra-9/continue", "after", "height"), 4),
                ("travessias", ("cases", "mar-8/continue", "source"), ""),
                ("travessias", ("cases", "pe-9/retorno", "track", -1, "xy"), [0, 0]),
                ("portos", ("ports", "JourneyPalletTownPortLodge", "track", -1, "unlocked"), False),
            ):
                with self.subTest(edition=ed, report=name, path=path):
                    self.key = f"{ed}/{name}.json"
                    self.changed = json.loads(self.data[self.key])
                    target = self.changed
                    for key in path[:-1]:
                        target = target[key]
                    target[path[-1]] = value
                    with self.assertRaises(AssertionError):
                        check()


if __name__ == "__main__":
    unittest.main()
