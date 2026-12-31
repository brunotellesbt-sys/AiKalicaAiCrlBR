"""Cruza as provas dos 73 mapas do apoio com a fila do #388 e a Flash do mGBA."""
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from struct import unpack_from
from unittest import TestCase, main
from zipfile import ZipFile

from gen1_4_downloads import rom_at_layer
from test_gen1_4_estabilidade_c import PAYLOAD, slots

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "Aqui/apoio-a-percursos-385"
BASE = HERE.parent / "mapas-385/mapas.tsv"
LAYER = "gen1-4-duplas-galactic"
EDITIONS = ("Normal", "Hard")
validate_save = run_path(str(HERE.parent / "provas-ia2-gen1-4/rodada-144/verificar.py"))["validate_save"]


def rows(path):
    with path.open() as table:
        return list(csv.DictReader(table, delimiter="\t"))


@lru_cache(maxsize=None)
def source_hash(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def coordinate(location, xy):
    return "%d.%d@%d,%d" % (*location, *xy)


def verify_flash(raw, expected_sha, expected_position, progress):
    _, (_, data) = slots(raw)
    x, y, group, number = unpack_from("<HHBB", data, PAYLOAD)
    if coordinate((group, number), (x, y)) != expected_position:
        raise AssertionError("destino da gravação")
    validate_save(raw, dict(map_id=expected_position, save_sha256=expected_sha,
                            grupo_numero=[group, number], depois_continue=[x, y], progresso=progress))


class Percursos(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = rows(HERE / "percursos.tsv")

    def test_fila_sem_sobreposicao(self):
        cases = [r["caso"] for r in self.table]
        self.assertEqual(len(cases), 57)
        self.assertEqual(len(set(cases)), 57)
        ids = [n for r in self.table for n in r["IDs_385"].split(",") if n]
        self.assertEqual(len(ids), 73)
        self.assertEqual(len(set(ids)), 73)
        for edition in EDITIONS:
            base = rows(BASE)
            historical = [r for r in base if r[edition + "_prova"] == "anterior"]
            houses = {r["id"] for r in historical if r["mapa"].startswith(
                ("JourneyFamilyBedroom", "JourneyFamilyLiving", "JourneyHoennBedroom", "JourneyHoennLiving"))}
            selection = [r for r in historical if r["id"] not in houses]
            self.assertEqual(len(houses), 58)
            previous = {r["id"] for r in base if r[edition + "_prova"] in ("porta", "dirigido")}
            self.assertEqual(len(previous), 528)
            self.assertEqual(len(previous | houses | set(ids)), 659)
            self.assertEqual(len({r["id"] for r in base}), 671)
            self.assertCountEqual(ids, [r["id"] for r in selection])
            self.assertEqual(Counter(r[edition + "_triagem"] for r in selection),
                             {"pendente_de_percurso": 27, "sem_par_reciproco": 46})

    def test_controles_posicoes_e_capturas(self):
        for edition in EDITIONS:
            digest = sha256(rom_at_layer(ROOT, edition, LAYER)).hexdigest()
            expected = set()
            with ZipFile(HERE / (edition + ".zip")) as z:
                for row in self.table:
                    case = row["caso"]
                    with self.subTest(edicao=edition, caso=case):
                        path = case + "/resultado.json"
                        expected.add(path)
                        d = json.loads(z.read(path))
                        self.assertEqual((d["edicao"], d["caso"], d["rom"]), (edition, case, digest))
                        self.assertEqual(d["bateria"], source_hash(d["origem"]))
                        self.assertTrue(d["controles"])
                        self.assertEqual(d["antes"]["insignias"], d["depois"]["insignias"])
                        points = d["detalhes"].get("pontos", []) + d["registros"]
                        self.assertEqual([coordinate(p["grupo_numero"], p["xy"]) for p in points],
                                         row["capturas_em_ordem"].split())
                        self.assertIn("continue.png", [p["arquivo"] for p in points])
                        self.assertTrue(points[-1].get("livre", d["detalhes"].get("titulo_apos_continue")))
                        indexes = [p["entrada"] for p in points]
                        self.assertEqual(indexes, sorted(set(indexes)))
                        self.assertLessEqual(indexes[-1], len(d["controles"]))
                        for point in points:
                            image = case + "/" + point["arquivo"]
                            expected.add(image)
                            raw = z.read(image)
                            self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
                            self.assertEqual(unpack_from(">II", raw, 16), (240, 160))
                        if case not in ("lost", "shoal0"):
                            observed = {coordinate(p["grupo_numero"], p["xy"]).split("@")[0] for p in points}
                            self.assertTrue(set(filter(None, row["IDs_385"].split(","))) <= observed)
                        if "destino" in d["detalhes"]:
                            self.assertEqual(points[1]["surf"], points[2]["surf"])
                            self.assertEqual(points[0]["surf"], points[-1]["surf"])
                        expected.add(case + "/" + self.save_info(d)[0])
                self.assertCountEqual(z.namelist(), expected)

    @staticmethod
    def save_info(d):
        if "save" in d["detalhes"]:
            s = d["detalhes"]["save"]
            return s["arquivo"], s["save_sha256"]
        (pair,) = d["baterias"].items()
        return pair

    def test_duas_geracoes_e_progresso(self):
        for edition in EDITIONS:
            with ZipFile(HERE / (edition + ".zip")) as z:
                for row in self.table:
                    case = row["caso"]
                    with self.subTest(edicao=edition, caso=case):
                        d = json.loads(z.read(case + "/resultado.json"))
                        name, digest = self.save_info(d)
                        progress = d["depois"]
                        if case == "caminhao":
                            self.assertTrue(d["detalhes"]["novo_jogo"])
                            self.assertFalse(progress["equipe"])
                            progress = dict(progress, insignias=[0, 0, 0])
                        verify_flash(z.read(case + "/" + name), digest, row["flash"], progress)

    def test_circuito_lost_cave_e_eventos(self):
        for edition in EDITIONS:
            with ZipFile(HERE / (edition + ".zip")) as z:
                def details(case):
                    return json.loads(z.read(case + "/resultado.json"))["detalhes"]

                current = [36, 12]
                visited = set()
                for step in details("lost")["trechos"]:
                    self.assertEqual(step["de"], current)
                    current = step["para"]
                    visited.add(tuple(current))
                self.assertEqual(current, [37, 50])
                self.assertEqual(visited, {(36, n) for n in range(13, 27)} | {(37, 50)})
                self.assertEqual(details("palace")["desfecho_batalha"], 9)
                self.assertTrue(details("pwt")["equipe_restaurada"])
                self.assertTrue(details("indigo")["vitoria"])
                self.assertTrue(details("hoenn")["titulo_apos_continue"])
                self.assertEqual(details("deposito"), dict(chave=True, deposito=True))

    def test_mares_e_blocos_na_rom(self):
        for edition in EDITIONS:
            rom = rom_at_layer(ROOT, edition, LAYER)

            def ptr(offset):
                return unpack_from("<I", rom, offset)[0] - 0x08000000

            with ZipFile(HERE / (edition + ".zip")) as z:
                tides = set()
                for case in ("shoal0", "shoal6"):
                    info = json.loads(z.read(case + "/resultado.json"))["detalhes"]
                    wet = info["entrada"]["alta"]
                    tides.add(wet)
                    for i, room in enumerate(("entrada", "interior")):
                        phase = info[room]
                        self.assertEqual(phase["alta"], wet)
                        number = (50 if wet else 46) + i
                        header = ptr(ptr(0x1516C90 + 24 * 4) + number * 4)
                        self.assertEqual(phase["layout"], unpack_from("<H", rom, header + 18)[0])
                        layout = ptr(header)
                        width, height = unpack_from("<II", rom, layout)
                        tiles = ptr(layout + 12)
                        self.assertEqual(len({(x, y) for x, y, _ in phase["amostras"]}), 8)
                        for x, y, word in phase["amostras"]:
                            self.assertTrue(0 <= x < width and 0 <= y < height)
                            self.assertEqual(word, unpack_from("<H", rom, tiles + 2 * (x + width * y))[0])
                self.assertEqual(tides, {False, True})

    def test_rejeita_retorno_errado_e_setor_danificado(self):
        with ZipFile(HERE / "Normal.zip") as z:
            raw = z.read("four/continue.sav")
            d = json.loads(z.read("four/resultado.json"))
        with self.assertRaisesRegex(AssertionError, "destino"):
            verify_flash(raw, sha256(raw).hexdigest(), "92.20@7,6", d["depois"])
        broken = bytes([raw[0] ^ 1]) + raw[1:]
        with self.assertRaisesRegex(AssertionError, "checksum"):
            verify_flash(broken, sha256(broken).hexdigest(), "37.15@0,35", d["depois"])


if __name__ == "__main__":
    main()
