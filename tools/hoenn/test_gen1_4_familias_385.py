"""Verifica o seletor, as evoluções e as capturas de #398 nas duas edições."""
from hashlib import sha256
import json
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from familias_385 import BASE, CASES, FULL, LEARNED, STONES
from gen1_4_downloads import rom_at_layer
from test_gen1_4_condicoes_385 import verify_case
from test_gen1_4_estabilidade_c import PAYLOAD, PROOF, ROOT, slots
from test_gen1_4_evolucoes_385 import ORDER, entries, verify_flash

LAYER = "gen1-4-familias-385"
BUILD = run_path(str(ROOT / "mods/hoenn" / LAYER / "montar.py"))
ARCHIVE = ROOT / "Aqui/familias-a-385"
FIELD = {
    "rota-111": ([0, 26], [8, 108], True, 194, 1405),
    "labirinto": ([37, 51], [36, 10], True, 222, 986),
    "seafoam": ([35, 83], [18, 11], False, None, 999),
}


class Families(TestCase):
    def test_layer(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                base = rom_at_layer(ROOT, ed, "gen1-4-pedras-385")
                rom = rom_at_layer(ROOT, ed, LAYER)
                self.assertTrue(BUILD["patch"](base) == rom)
                self.assertTrue(BUILD["install"](base, ed) == rom)
                self.assertTrue(BUILD["parent"](rom, ed) == base)
                with self.assertRaises(ValueError):
                    BUILD["patch"](rom)
                self.assertCountEqual(entries(rom, 133), [(3, i, t, []) for i, t in STONES.values()])
                self.assertEqual(set(BUILD["TARGETS"]), {c.target for c in [*CASES.values(), *FULL.values()]
                                                        if c.source != c.target and c.target > 493})
                self.assertEqual(set(BUILD["SWIMMERS"]),
                                 {298, 691, 781, 852, 853, 875, 904, 998, 1224, 986, 1405})
                for name in ("wyrdeer", "annihilape", "sirfetchd", "ursaluna"):
                    c = CASES[name]
                    self.assertIn((1, c.level + 1, c.target, []), entries(rom, c.source))
                # Conservar os dois golpes de nível 21, na ordem apresentada pelo menu.
                self.assertEqual(unpack_from("<4H", rom, BUILD["LEARN"] + 24), (36, 21, 756, 21))

    def test_stability(self):
        for ed in ("Normal", "Hard"):
            with self.subTest(edition=ed):
                digest = sha256(rom_at_layer(ROOT, ed, LAYER)).hexdigest()
                folder = ARCHIVE / "estabilidade"
                final = json.loads((folder / f"{ed}.json").read_bytes())
                habitats = json.loads((folder / f"habitats-{ed}.json").read_bytes())
                self.assertEqual((final["rom"], habitats["rom"]), (digest, digest))
                self.assertEqual(len(final["cases"]), 20)
                self.assertEqual((final["mixed"]["menus"], final["mixed"]["battles"]), (30, 10))
                for result in (*final["cases"].values(), *final["tower"], final["mixed"],
                               habitats["travel_memory"], habitats["draws_memory"]):
                    self.assertIsNone(result["error"])
                    self.assertFalse(result["allocation_errors"])
                self.assertEqual(len(habitats["routes"]), 108)
                for lane, rows in habitats["routes"]:
                    self.assertGreaterEqual(len(rows), 3)
                    self.assertEqual(rows[0]["position"], rows[-1]["position"])
                    for step in rows:
                        self.assertTrue(step["field"] and step["control"])
                        self.assertEqual(step["surf"], lane[1] == 1)

    def evidence(self, ed, batch, names):
        with ZipFile(PROOF / f"{ed}.zip") as z:
            seed = z.read("prisao/dezoito.sav")
        prev = slots(seed)[1]
        rom = rom_at_layer(ROOT, ed, "gen1-4-pedras-385" if batch.startswith("base") else LAYER)
        digest = sha256(rom).hexdigest()
        with ZipFile(ARCHIVE / f"{batch}{ed}.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual({p.split("/")[0] for p in z.namelist()}, set(names))
            for name in names:
                with self.subTest(edition=ed, batch=batch, case=name):
                    log = json.loads(z.read(f"{name}/resultado.json"))
                    raw = z.read(f"{name}/final.sav")
                    self.assertEqual((log["edicao"], log["caso"]), (ed, name))
                    self.assertEqual(log["origem"], sha256(seed).hexdigest())
                    self.assertEqual(log["rom"], digest)
                    self.assertEqual(log["save"]["save_sha256"], sha256(raw).hexdigest())
                    self.assertEqual(log["depois"], log["retorno"])
                    verify_flash(raw, prev, rom, log["retorno"])
                    # Ler os quatro golpes diretamente do bloco de ataques na Flash.
                    block = slots(raw)[1][1][PAYLOAD:]
                    for index, mon in enumerate(log["retorno"]["equipe"]):
                        offset = 568 + 100 * index
                        pid, owner = unpack_from("<II", block, offset)
                        moves = offset + 32 + 12 * rom[ORDER + 24 + pid % 24]
                        a, b = unpack_from("<II", block, moves)
                        key = pid ^ owner
                        self.assertEqual([a ^ key, b ^ key],
                                         [lo | hi << 16 for lo, hi in zip(mon["golpes"][::2], mon["golpes"][1::2])])
                    shots = ["antes", "depois"]
                    if "campo" in batch:
                        shots.extend(["encontro", "bola"])
                    if batch == "completos-":
                        shots.append("golpe-1")
                        if name in ("wyrdeer", "annihilape"):
                            shots.append("golpe-2")
                    for shot in shots:
                        png = z.read(f"{name}/{shot}.png")
                        self.assertEqual(unpack_from(">II", png, 16), (240, 160))
                    yield name, log

    def test_menu(self):
        self.assertEqual(len(CASES), 40)
        for ed in ("Normal", "Hard"):
            for batch, cases in (("base-", BASE), ("", CASES), ("completos-", FULL)):
                for name, log in self.evidence(ed, batch, cases):
                    with self.subTest(edition=ed, batch=batch, case=name):
                        case = cases[name]
                        verify_case(case, log)
                        mon = log["retorno"]["equipe"][0]
                        if not batch and name == "wyrdeer":
                            self.assertEqual(mon["golpes"], [33, 36, 756, 0])
                        if batch == "completos-":
                            initial = log["antes"]["equipe"][0]["golpes"]
                            self.assertTrue(all(initial) and all(mon["golpes"]))
                            self.assertNotIn(LEARNED[name], initial)
                            self.assertIn(LEARNED[name], mon["golpes"])
                            if name in ("wyrdeer", "annihilape"):
                                self.assertIn(36 if name == "wyrdeer" else 325, mon["golpes"])
                            if case.source == 206:
                                self.assertEqual(mon["especie"], 1374 if mon["pid"] % 100 == 0 else 1373)

    def test_field(self):
        for ed in ("Normal", "Hard"):
            inputs = {}
            for batch in ("base-campo-", "campo-"):
                names = [name for name, row in FIELD.items() if row[3] or batch == "campo-"]
                for name, log in self.evidence(ed, batch, names):
                    with self.subTest(edition=ed, batch=batch, case=name):
                        place, point, surf, old, new = FIELD[name]
                        self.assertEqual((log["mapa"], log["xy"], log["surf"]), (place, point, surf))
                        self.assertEqual(log["save"]["grupo_numero"], place)
                        self.assertFalse(log["flags"] & 8)
                        self.assertEqual(log["antes"]["mochila"], [[4, 1]])
                        self.assertEqual(log["retorno"]["mochila"], [])
                        self.assertEqual(len(log["antes"]["equipe"]), 1)
                        lead, caught = log["retorno"]["equipe"]
                        self.assertEqual(lead["especie"], 260)
                        self.assertEqual(caught["especie"], old if batch.startswith("base") else new)
                        for key in ("especie", "nivel", "golpes", "ps", "maximo"):
                            self.assertEqual(caught[key], log["encontro"][key])
                        step, = log["usos"]
                        controls = log["controles"][step["inicio"]:step["fim"]]
                        self.assertIn(128, [k for k, *_ in controls])
                        if name in inputs:
                            self.assertEqual(controls, inputs[name])
                        inputs[name] = controls


if __name__ == "__main__":
    main()
