"""Controles negativos em memória. Nunca regravar o arquivo de provas."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from zipfile import ZipFile

from conferir import OUT, reference, rows, verify


class Substitution:
    def __init__(self, archive, path, value):
        self.archive = archive
        self.path = path
        self.value = value

    def read(self, name):
        return self.value if name == self.path else self.archive.read(name)


class ProofChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = rows(OUT / "mapas.tsv"), rows(OUT / "saltos.tsv")
        cls.proof = ZipFile(OUT / "provas.zip")
        cls.addClassCleanup(cls.proof.close)

    def refuse(self, ed, path, content):
        copy = Substitution(self.proof, f"{ed}/{path}", content)
        with self.assertRaises(AssertionError):
            verify(copy, ed, self.data)

    def test_explicit_folder_must_hold_the_exact_reference(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, IA4_ROMS_256=folder):
            with self.assertRaises(FileNotFoundError):
                reference("Hard")
            (Path(folder) / "Pokemon-Journey-Gen1-4-Hard.gba").write_bytes(b"outra")
            with self.assertRaisesRegex(ValueError, "#256"):
                reference("Hard")

    def test_real_evidence(self):
        for ed in ("Normal", "Hard"):
            verify(self.proof, ed, self.data)

    def test_cannot_reuse_save_from_another_landing(self):
        self.refuse(
            "Normal", "24-1_13-13.sav", self.proof.read("Normal/24-1_14-13.sav")
        )

    def test_bridge_wrong_level(self):
        path = "24-43_19-39.json"
        log = json.loads(self.proof.read("Hard/" + path))
        next(step for step in log["observado"] if step[2] == 4)[2] = 3
        self.refuse("Hard", path, json.dumps(log))

    def test_cannot_walk_on_last_water_tile(self):
        path = "travessia/percurso.json"
        log = json.loads(self.proof.read("Normal/" + path))
        first = log["ida"][12]["observado"][0]
        self.assertEqual(first, [24, 45, 19, 14, 1, 8])
        first[-1] = 1
        self.refuse("Normal", path, json.dumps(log))

    def test_missing_detour(self):
        path = "meteoro/percurso.json"
        log = json.loads(self.proof.read("Hard/" + path))
        log["escada"].pop()
        self.refuse("Hard", path, json.dumps(log))

    def test_bike_required(self):
        path = "granito/percurso.json"
        log = json.loads(self.proof.read("Normal/" + path))
        next(row for row in log["voltas"]["24-9_10-3"]["passos"] if row[-1] == 2)[
            -1
        ] = 1
        self.refuse("Normal", path, json.dumps(log))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use sem -O")
    unittest.main()
