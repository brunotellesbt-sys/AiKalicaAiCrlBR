"""Exercise the Actions download using small fixtures, not real cartridges."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from edition_bundle import bundle


class Download(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "site"
        self.output = Path(tmp.name) / "bundle"
        (self.site / "games").mkdir(parents=True)

        def asset(filename):
            data = filename.encode()
            path = self.site / filename
            path.write_bytes(data)
            return dict(file=path.name, bytes=len(data), sha256=sha256(data).hexdigest())

        variants = []
        for generation in (4, 9):
            for mode in ("Normal", "Hard"):
                row = asset(f"games/Pokemon-Journey-Gen1-{generation}-{mode}.gba")
                if generation == 4:
                    row["atlas"] = asset("atlas-gen1-4.png")
                variants.append(row)
        self.catalog = dict(validated=True, variants=variants, atlas=asset("atlas-atual.png"))
        self.write_catalog()
        review = asset("games/Pokemon-Journey-TESTE.gba")
        (self.site / "games/review.json").write_text(json.dumps(review))

    def write_catalog(self):
        (self.site / "games/versions.json").write_text(json.dumps(self.catalog))

    def test_exact_download(self):
        expected = {f.relative_to(self.site): f.read_bytes() for f in self.site.rglob("*") if f.is_file()}
        self.assertEqual(len(expected), 9)
        (self.site / "games/private.sav").touch()
        bundle(self.site, self.output)
        self.assertEqual({p.relative_to(self.output): p.read_bytes()
                          for p in self.output.rglob("*") if p.is_file()}, expected)

    def test_missing_gen14_map(self):
        (self.site / "atlas-gen1-4.png").unlink()
        with self.assertRaises(FileNotFoundError):
            bundle(self.site, self.output)

    def test_wrong_atlas_even_if_present(self):
        (self.site / "atlas-gen1-4.png").write_bytes(b"stale")
        with self.assertRaisesRegex(ValueError, "digest"):
            bundle(self.site, self.output)

    def test_editions_cannot_disagree(self):
        self.catalog["variants"][1]["atlas"]["sha256"] = "0" * 64
        self.write_catalog()
        with self.assertRaisesRegex(ValueError, "disagree"):
            bundle(self.site, self.output)

    def test_wrong_rom(self):
        (self.site / "games/Pokemon-Journey-Gen1-4-Hard.gba").write_bytes(b"incomplete")
        with self.assertRaisesRegex(ValueError, "digest"):
            bundle(self.site, self.output)
